#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'
FRONTDOOR = Path(__file__).resolve().parents[2] / 'orchestration-frontdoor' / 'scripts' / 'local_queue_fallback.py'


def run(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    # 1. 复杂任务 + 工程纪律门禁
    q = '按 Governor 处理：目标：做一份 GitHub 源码深度分析；完成标准：有证据、有结论、有文档；约束：先不要外发。'
    gate = run(['python3', str(SCRIPTS / 'meta_gate.py'), q])
    assert gate['mode'] == 'algorithmic', gate
    assert gate['plan_required'] is True, gate
    assert gate['verification_required'] is True, gate

    route = run(['python3', str(SCRIPTS / 'route_task.py'), q])
    assert 'checkpoints' in route and len(route['checkpoints']) >= 3, route
    assert 'verification_steps' in route and len(route['verification_steps']) >= 2, route

    # 2. 模拟长任务推进 + 本地 continuation
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        queue = base / 'QUEUE.md'
        queue.write_text(
            '# Task Queue\n\n## Ready\n\n- [ ] @tech-explorer-agent: governor stress task\n  - Goal: stress\n  - Done: done\n  - Blocked: none\n  - Reply: reply\n  - Runtime: current-session\n\n## In Progress\n\n## Blocked\n\n## Done\n',
            encoding='utf-8'
        )
        session_state = base / 'SESSION-STATE.md'
        fallback = run([
            'python3', str(FRONTDOOR),
            '--queue', str(queue),
            '--title', '@tech-explorer-agent: governor stress task',
            '--session-state', str(session_state),
        ])
        assert fallback['transition'] == 'Ready -> In Progress', fallback

        # 3. 记录执行并反省
        ledger = base / 'execution-ledger.jsonl'
        ledger.write_text('\n'.join([
            json.dumps({
                'task_type': 'research_delivery',
                'selected_template': 'research_delivery',
                'selected_skills': ['web_fetch','read'],
                'success': True,
                'planned': True,
                'verified': True,
                'delivered': True,
                'phase_count': 4,
                'source_input': q,
            }, ensure_ascii=False),
            json.dumps({
                'task_type': 'doc_delivery',
                'selected_template': 'doc_delivery',
                'selected_skills': ['feishu_create_doc'],
                'success': False,
                'planned': False,
                'verified': False,
                'delivered': False,
                'failure_mode': 'premature completion',
                'error_text': '任务未验证就宣称完成',
            }, ensure_ascii=False)
        ]) + '\n', encoding='utf-8')

        reflect = run(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(base), '--trajectory-agent', 'tech-explorer-agent', '--trajectory-days', '1'])
        assert reflect['templates']['research_delivery']['plan_rate'] == 1.0, reflect
        assert reflect['templates']['doc_delivery']['fault_types']['process_fault'] >= 1, reflect

    print(json.dumps({'ok': True, 'gate': gate, 'route': route, 'fallback': fallback, 'reflect': reflect}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
