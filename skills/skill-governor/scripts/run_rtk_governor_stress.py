#!/usr/bin/env python3
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
SCRIPTS = ROOT / 'scripts'


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def run_hook(command: str, output: str):
    return run_json(['python3', str(SCRIPTS / 'rtk_router_hook.py'), '--command', command, '--output', output])


def main():
    cases = [
        {
            'name': 'autonomous-short-git-status',
            'text': '帮我看下 git status 就行',
            'command': 'git status --short',
            'output': ' M file1.py\n?? new.txt\n',
            'expected_gate': 'autonomous',
        },
        {
            'name': 'algorithmic-research-find',
            'text': '帮我做 GitHub 源码深度分析并交付飞书文档',
            'command': 'find skills -maxdepth 3 -type f | sort',
            'output': '\n'.join([f'skills/mod{i}/file{i}.py' for i in range(1, 121)]),
            'expected_gate': 'algorithmic',
        },
        {
            'name': 'guarded-config-read',
            'text': '修改配置前先检查，目标：改模型绑定；完成标准：可回退；约束：先不要执行外发',
            'command': 'read /tmp/config.json',
            'output': '\n'.join([f'line {i}: config value' for i in range(160)]),
            'expected_gate': 'guarded',
        },
        {
            'name': 'algorithmic-web-fetch',
            'text': '调研这个网页并总结成文档报告',
            'command': 'web_fetch https://example.com',
            'output': '<html><head><style>body{color:red}</style><script>var x=1</script></head><body><h1>Title</h1><p>This is a very long useful paragraph for web fetch compression stress test with a lot of readable content and extra details.</p></body></html>',
            'expected_gate': 'algorithmic',
        },
        {
            'name': 'algorithmic-session-history',
            'text': '分析这段会话历史并总结问题',
            'command': 'sessions_history current',
            'output': '\n'.join(['user: explain project state'] + [f'assistant: Status update number {i}.' for i in range(25)] + ['tool: tool_call get_events']),
            'expected_gate': 'algorithmic',
        },
    ]

    results = []
    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)
        for case in cases:
            gate = run_json(['python3', str(SCRIPTS / 'meta_gate.py'), case['text']])
            route = run_json(['python3', str(SCRIPTS / 'route_task.py'), case['text']])
            shadow = run_json(['python3', str(SCRIPTS / 'shadow_mode.py'), case['text'], '--record', '--data-dir', str(data_dir)])
            hook = run_hook(case['command'], case['output'])
            record_payload = {
                'task_type': route.get('template') or 'autonomous_task',
                'selected_template': route.get('template') or 'autonomous_task',
                'selected_skills': route.get('candidate_skills') or [],
                'success': True,
                'planned': gate.get('plan_required', False),
                'verified': True,
                'delivered': gate.get('acceptance_level') == 'execution+delivery',
                'source_input': case['text'],
                'notes': case['name'],
            }
            ledger_row = run_json(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps(record_payload, ensure_ascii=False)])
            results.append({
                'name': case['name'],
                'gate_mode': gate['mode'],
                'expected_gate': case['expected_gate'],
                'route_template': route.get('template'),
                'hook': hook,
                'ledger_input_hash': ledger_row.get('input_hash'),
                'shadow_input_hash': shadow.get('input_hash'),
                'gate_ok': gate['mode'] == case['expected_gate'],
            })

        reflect = run_json(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-agent', 'tech-explorer-agent', '--trajectory-days', '1'])
        metrics = run_json(['python3', str(SCRIPTS / 'shadow_metrics.py'), '--data-dir', str(data_dir)])
        prep = run_json(['python3', str(SCRIPTS / 'prepare_evolution_writeback.py'), '--data-dir', str(data_dir)])

        gate_modes = Counter(r['gate_mode'] for r in results)
        applied = [r for r in results if r['hook']['use_compressed']]
        skipped = [r for r in results if not r['hook']['use_compressed']]
        avg_savings_when_applied = round(sum(r['hook']['savings_rate_est'] for r in applied) / len(applied), 4) if applied else 0
        overall_estimated_savings = round(sum(r['hook']['savings_rate_est'] for r in results) / len(results), 4) if results else 0

        payload = {
            'total_cases': len(results),
            'gate_mode_breakdown': dict(gate_modes),
            'proxy_applied_count': len(applied),
            'proxy_skipped_count': len(skipped),
            'avg_savings_when_applied': avg_savings_when_applied,
            'overall_estimated_savings': overall_estimated_savings,
            'shadow_alignment_rate': metrics['alignment']['alignment_rate'],
            'join_coverage_rate': metrics['alignment']['join_coverage_rate'],
            'phase3_candidates': prep['candidate_count'],
            'results': results,
            'reflect_summary': {
                'runs': reflect['runs'],
                'templates': list(reflect['templates'].keys()),
            },
            'note': 'Stress run validates gate -> route -> shadow -> RTK hook -> record -> reflect -> shadow_metrics chain.'
        }

        out = DATA / 'rtk-governor-stress.json'
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
