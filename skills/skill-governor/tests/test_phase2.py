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
    q1 = '帮我做 GitHub 源码深度分析并交付飞书文档'
    q2 = '删除旧配置并重启服务'
    shadow = run(['python3', str(SCRIPTS / 'shadow_mode.py'), q1])
    assert shadow['gate']['mode'] == 'algorithmic', shadow
    assert shadow['route']['template'] == 'research_delivery', shadow

    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)
        ledger = data_dir / 'execution-ledger.jsonl'
        ledger.write_text(
            '\n'.join([
                json.dumps({
                    'task_type': 'incident_diagnosis',
                    'selected_template': 'incident_diagnosis',
                    'selected_skills': ['openclaw-admin'],
                    'success': False,
                    'failure_mode': 'gateway timeout',
                    'error_text': 'gateway timeout after 10000ms',
                }, ensure_ascii=False),
                json.dumps({
                    'task_type': 'doc_delivery',
                    'selected_template': 'doc_delivery',
                    'selected_skills': ['feishu_create_doc'],
                    'success': False,
                    'delivery_failed': True,
                    'failure_mode': 'doc_url missing',
                }, ensure_ascii=False),
            ]) + '\n',
            encoding='utf-8'
        )
        reflect = run(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir)])
        assert reflect['templates']['incident_diagnosis']['fault_types']['tool_fault'] >= 1, reflect
        assert reflect['templates']['doc_delivery']['fault_types']['delivery_fault'] >= 1, reflect

        queue = data_dir / 'QUEUE.md'
        queue.write_text(
            '# Task Queue\n\n## Ready\n\n- [ ] @tech-explorer-agent: demo phase2 task\n  - Goal: demo\n  - Done: done\n  - Blocked: none\n  - Reply: reply\n  - Runtime: subagent\n\n## In Progress\n\n## Blocked\n\n## Done\n',
            encoding='utf-8'
        )
        session_state = data_dir / 'SESSION-STATE.md'
        fallback = run([
            'python3', str(FRONTDOOR),
            '--queue', str(queue),
            '--title', '@tech-explorer-agent: demo phase2 task',
            '--session-state', str(session_state),
        ])
        assert fallback['transition'] == 'Ready -> In Progress', fallback
        assert 'In Progress' in queue.read_text(encoding='utf-8'), 'queue not updated'
        assert 'local fallback continuation' in session_state.read_text(encoding='utf-8'), 'session state not updated'

    print(json.dumps({'ok': True, 'shadow': shadow, 'reflect': reflect, 'fallback': fallback}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
