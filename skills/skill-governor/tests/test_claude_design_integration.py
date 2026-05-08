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
    q1 = '按 Governor 处理：帮我做 GitHub 源码深度分析并交付飞书文档'
    gate = run(['python3', str(SCRIPTS / 'meta_gate.py'), q1])
    assert gate['mode'] == 'algorithmic', gate
    assert gate['plan_required'] is True, gate
    assert gate['verification_required'] is True, gate
    assert gate['structured_questioning_required'] is True, gate
    assert len(gate['structured_question_pack']) >= 5, gate

    route = run(['python3', str(SCRIPTS / 'route_task.py'), q1])
    assert 'structured_question_pack' in route and len(route['structured_question_pack']) >= 5, route
    assert route['verifier_mode'] == 'separated_verifier', route
    assert route['snip_strategy'] == 'mark_after_checkpoint', route
    assert 'verifier' in route['acceptance_levels'], route

    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)

        row = run([
            'python3', str(SCRIPTS / 'record_execution.py'),
            '--data-dir', str(data_dir),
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
                'verifier_mode': 'separated_verifier'
            }, ensure_ascii=False)
        ])
        assert row['context_snip_candidate'] is True, row
        assert row['verifier_mode'] == 'separated_verifier', row

        task = data_dir / 'task.json'
        task.write_text(json.dumps({
            'task_name': 'acceptance-demo',
            'workorders': [
                {'id': 'CD2', 'status': 'done', 'verifier_mode': 'separated_verifier'},
                {'id': 'CD3', 'status': 'review_pending', 'verifier_mode': 'separated_verifier'},
                {'id': 'CD4', 'status': 'blocked', 'verifier_mode': 'separated_verifier'}
            ]
        }, ensure_ascii=False), encoding='utf-8')

        accept = run(['python3', str(SCRIPTS / 'governor_acceptance_runner.py'), '--task', str(task)])
        assert accept['accepted_count'] == 1, accept
        assert accept['followup_count'] == 2, accept
        assert accept['separated_verifier_count'] == 3, accept

    print(json.dumps({'ok': True, 'gate': gate, 'route': route, 'accept': accept}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
