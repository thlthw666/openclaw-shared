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
    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)
        shadow = run(['python3', str(SCRIPTS / 'shadow_mode.py'), q1, '--record', '--data-dir', str(data_dir)])
        assert shadow['gate']['mode'] == 'algorithmic', shadow
        assert shadow['route']['template'] == 'research_delivery', shadow
        assert shadow['input_hash'], shadow

        rec1 = run(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps({
            'task_type': 'research_delivery',
            'selected_template': 'research_delivery',
            'selected_skills': ['web_fetch', 'read'],
            'success': True,
            'source_input': q1,
        }, ensure_ascii=False)])
        assert rec1['input_hash'] == shadow['input_hash'], (rec1, shadow)

        run(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps({
            'task_type': 'incident_diagnosis',
            'selected_template': 'incident_diagnosis',
            'selected_skills': ['openclaw-admin'],
            'success': False,
            'planned': True,
            'verified': False,
            'delivered': False,
            'failure_mode': 'gateway timeout',
            'error_text': 'gateway timeout after 10000ms',
            'source_input': '系统 timeout 了，帮我排障',
        }, ensure_ascii=False)])
        run(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps({
            'task_type': 'doc_delivery',
            'selected_template': 'doc_delivery',
            'selected_skills': ['feishu_create_doc'],
            'success': False,
            'planned': True,
            'verified': False,
            'delivered': False,
            'delivery_failed': True,
            'failure_mode': 'doc_url missing',
            'source_input': '帮我交付飞书文档总结',
        }, ensure_ascii=False)])

        reflect = run(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-agent', 'tech-explorer-agent', '--trajectory-days', '1'])
        assert reflect['templates']['incident_diagnosis']['fault_types']['tool_fault'] >= 1, reflect
        assert reflect['templates']['doc_delivery']['fault_types']['delivery_fault'] >= 1, reflect
        assert 'trajectory' in reflect, reflect

        metrics = run(['python3', str(SCRIPTS / 'shadow_metrics.py'), '--data-dir', str(data_dir)])
        assert metrics['joined_comparisons'] >= 1, metrics
        assert metrics['alignment']['alignment_rate'] == 1.0, metrics
        assert metrics['ledger_joinable_runs'] >= 3, metrics
        assert metrics['alignment']['join_coverage_rate'] is not None, metrics

        prep = run(['python3', str(SCRIPTS / 'prepare_evolution_writeback.py'), '--data-dir', str(data_dir)])
        assert 'candidate_count' in prep, prep
        assert 'by_source' in prep, prep

        queue = data_dir / 'QUEUE.md'
        queue.write_text(
            '# Task Queue\n\n## Ready\n\n- [ ] @tech-explorer-agent: demo phase3 task\n  - Goal: demo\n  - Done: done\n  - Blocked: none\n  - Reply: reply\n  - Runtime: subagent\n\n## In Progress\n\n## Blocked\n\n## Done\n',
            encoding='utf-8'
        )
        session_state = data_dir / 'SESSION-STATE.md'
        fallback = run([
            'python3', str(FRONTDOOR),
            '--queue', str(queue),
            '--title', '@tech-explorer-agent: demo phase3 task',
            '--session-state', str(session_state),
        ])
        assert fallback['transition'] == 'Ready -> In Progress', fallback
        assert 'local fallback continuation' in session_state.read_text(encoding='utf-8'), 'session state not updated'

    print(json.dumps({'ok': True, 'shadow': shadow, 'reflect': reflect, 'metrics': metrics, 'prep': prep, 'fallback': fallback}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
