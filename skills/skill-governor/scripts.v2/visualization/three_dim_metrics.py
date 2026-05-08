#!/usr/bin/env python3
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path('/root/.openclaw/workspace-tech-explorer-agent')
PILOT_SCRIPT = ROOT / 'skills' / 'gateway-management' / 'scripts' / 'analyze_pilot_log.py'
LEDGER_PATH = ROOT / 'skills' / 'skill-governor' / 'data' / 'execution-ledger.jsonl'


def load_jsonl(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            continue
    return rows


def main():
    ap = argparse.ArgumentParser(description='Build WK2 three-dimension Governor metrics.')
    ap.add_argument('--agent', default='tech-explorer-agent')
    ap.add_argument('--since', default='2026-04-19T23:41:00Z')
    ap.add_argument('--output', default='')
    args = ap.parse_args()

    pilot = json.loads(subprocess.check_output([
        'python3', str(PILOT_SCRIPT), '--agent', args.agent, '--since', args.since
    ], text=True))

    rows = load_jsonl(LEDGER_PATH)
    scope = {'workflow_structuring', 'incident_diagnosis', 'doc_delivery', 'research_delivery', 'autonomous_task', 'ops_change', 'bitable_design'}
    filtered = [r for r in rows if r.get('selected_template') in scope]
    live = [r for r in filtered if r.get('result_class') == 'live']
    replay = [r for r in filtered if r.get('result_class') == 'replay']
    retrospective = [r for r in filtered if r.get('result_class') == 'retrospective']

    result = {
        'agent': args.agent,
        'since': args.since,
        'token_plane': {
            'counts': pilot.get('counts', {}),
            'applied_avg_savings': pilot.get('applied_avg_savings'),
            'core_exec_applied_avg_savings': pilot.get('core_exec_applied_avg_savings'),
        },
        'execution_plane': {
            'ledger_runs': len(filtered),
            'live_runs': len(live),
            'replay_runs': len(replay),
            'retrospective_runs': len(retrospective),
            'live_success_rate': round(sum(1 for r in live if r.get('success')) / len(live), 4) if live else None,
            'live_verify_rate': round(sum(1 for r in live if r.get('verified')) / len(live), 4) if live else None,
            'live_delivery_rate': round(sum(1 for r in live if r.get('delivered')) / len(live), 4) if live else None,
        },
        'stability_plane': {
            'stale_session_live_runs': sum(1 for r in live if r.get('stale_session')),
            'fallback_or_retry_proxy': pilot.get('counts', {}).get('skipped', 0) + pilot.get('counts', {}).get('bypassed', 0),
            'note': '当前以 skipped+bypassed 作为 fallback/retry 压力代理指标；后续可接 runtime 真 retry/fallback 事件。'
        },
        'note': 'WK2 three-dimension view = token_plane + execution_plane + stability_plane. Replay/retrospective runs are split out of live success-rate.'
    }

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text, encoding='utf-8')
        print(args.output)
    else:
        print(text)


if __name__ == '__main__':
    main()
