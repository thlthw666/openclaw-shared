#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def run(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    # 1. 无计划的复杂任务应被识别为需要 plan
    q1 = '按 Governor 处理：帮我做 GitHub 源码深度分析并交付飞书文档'
    gate = run(['python3', str(SCRIPTS / 'meta_gate.py'), q1])
    assert gate['mode'] == 'algorithmic', gate
    assert gate['plan_required'] is True, gate
    assert gate['verification_required'] is True, gate
    assert gate['acceptance_level'] == 'execution+delivery', gate

    route = run(['python3', str(SCRIPTS / 'route_task.py'), q1])
    assert 'checkpoints' in route and len(route['checkpoints']) >= 3, route
    assert 'verification_steps' in route and len(route['verification_steps']) >= 2, route
    assert 'acceptance_levels' in route and 'delivery' in route['acceptance_levels'], route

    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)
        ledger = data_dir / 'execution-ledger.jsonl'
        ledger.write_text('\n'.join([
            json.dumps({
                'task_type': 'research_delivery',
                'selected_template': 'research_delivery',
                'selected_skills': ['web_fetch'],
                'success': True,
                'planned': True,
                'verified': True,
                'delivered': True,
                'phase_count': 4,
                'source_input': q1,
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

        reflect = run(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-agent', 'tech-explorer-agent', '--trajectory-days', '1'])
        assert reflect['templates']['research_delivery']['plan_rate'] == 1.0, reflect
        assert reflect['templates']['research_delivery']['verify_rate'] == 1.0, reflect
        assert reflect['templates']['research_delivery']['delivery_rate'] == 1.0, reflect
        assert reflect['templates']['doc_delivery']['fault_types']['process_fault'] >= 1, reflect

    print(json.dumps({'ok': True, 'gate': gate, 'route': route, 'reflect': reflect}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
