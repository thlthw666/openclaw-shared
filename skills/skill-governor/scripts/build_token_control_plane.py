#!/usr/bin/env python3
import argparse
import json
from collections import defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description='Build Governor token control-plane suggestions from pilot log.')
    ap.add_argument('--log', default='/root/.openclaw/logs/rtk-governor-pilot.jsonl')
    ap.add_argument('--agent', default='tech-explorer-agent')
    ap.add_argument('--since', default='2026-04-17T09:27:03Z')
    ap.add_argument('--output', default='')
    args = ap.parse_args()

    path = Path(args.log)
    rows = []
    for line in path.read_text().splitlines():
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get('agentId') != args.agent:
            continue
        if str(obj.get('ts', '')) < args.since:
            continue
        rows.append(obj)

    applied = defaultdict(list)
    bypassed = defaultdict(list)
    skipped = defaultdict(int)
    for r in rows:
        mode = r.get('mode', 'generic')
        if r.get('event') == 'tool_result_persist_applied':
            applied[mode].append(float(r.get('savings', 0) or 0))
        elif r.get('event') == 'tool_result_persist_bypassed':
            bypassed[mode].append(float(r.get('savings', 0) or 0))
        elif r.get('event') == 'tool_result_persist_skipped':
            skipped[mode] += 1

    suggestions = []
    all_modes = sorted(set(applied) | set(bypassed) | set(skipped))
    for mode in all_modes:
        a = applied.get(mode, [])
        b = bypassed.get(mode, [])
        a_avg = round(sum(a) / len(a), 4) if a else None
        if a and a_avg is not None and a_avg >= 0.5:
            policy = 'prefer_apply'
        elif b and (not a or (a_avg is not None and a_avg < 0.15)):
            policy = 'prefer_bypass'
        elif skipped.get(mode, 0) > 0 and not a and not b:
            policy = 'keep_skip'
        else:
            policy = 'observe'
        suggestions.append({
            'mode': mode,
            'applied_count': len(a),
            'applied_avg_savings': a_avg,
            'bypassed_count': len(b),
            'skipped_count': skipped.get(mode, 0),
            'recommended_policy': policy,
        })

    result = {
        'since': args.since,
        'agent': args.agent,
        'suggestions': suggestions,
    }
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        out = Path(args.output)
        out.write_text(text)
        print(str(out))
    else:
        print(text)


if __name__ == '__main__':
    main()
