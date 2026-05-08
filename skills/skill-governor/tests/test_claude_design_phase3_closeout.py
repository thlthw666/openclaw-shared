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
    task = '按 Governor 处理：帮我做 GitHub 源码深度分析并交付飞书文档'

    ask = run([
        'python3', str(SCRIPTS / 'runtime_dispatcher.py'),
        '--task', task
    ])
    assert ask['action'] == 'ask_user', ask

    spawn = run([
        'python3', str(SCRIPTS / 'runtime_dispatcher.py'),
        '--task', task,
        '--have-user-answers',
        '--have-artifact-summary'
    ])
    assert spawn['action'] == 'spawn_verifier', spawn

    apply_step = run([
        'python3', str(SCRIPTS / 'runtime_dispatcher.py'),
        '--task', task,
        '--have-user-answers',
        '--have-artifact-summary',
        '--have-snip-batch'
    ])
    assert apply_step['action'] == 'apply_snip', apply_step

    with tempfile.TemporaryDirectory() as td:
        batch_path = Path(td) / 'batch.json'
        applied_path = Path(td) / 'applied.json'
        batch_path.write_text(json.dumps({
            'items': [
                {
                    'task_id': 's1',
                    'input_hash': 'h1',
                    'timestamp': '2026-04-21T06:50:00+08:00',
                    'snip_reason': 'verified+delivered closeout',
                    'safe_to_snip': True
                },
                {
                    'task_id': 's2',
                    'input_hash': 'h2',
                    'timestamp': '2026-04-21T06:51:00+08:00',
                    'snip_reason': 'candidate_only',
                    'safe_to_snip': False
                }
            ]
        }, ensure_ascii=False), encoding='utf-8')

        applied = run([
            'python3', str(SCRIPTS / 'snip_apply_runner.py'),
            '--batch', str(batch_path),
            '--applied-ledger', str(applied_path)
        ])
        assert applied['newly_applied_count'] == 1, applied
        assert applied['closeout_state'] == 'runtime_closeout_ready', applied

        closeout = run([
            'python3', str(SCRIPTS / 'runtime_dispatcher.py'),
            '--task', task,
            '--have-user-answers',
            '--have-artifact-summary',
            '--have-snip-batch',
            '--snip-applied'
        ])
        assert closeout['action'] == 'closeout', closeout
        assert closeout['closeout_state'] == 'runtime_closeout_ready', closeout

        # idempotency
        applied_again = run([
            'python3', str(SCRIPTS / 'snip_apply_runner.py'),
            '--batch', str(batch_path),
            '--applied-ledger', str(applied_path)
        ])
        assert applied_again['newly_applied_count'] == 0, applied_again
        assert applied_again['closeout_state'] == 'runtime_closeout_ready', applied_again

    print(json.dumps({'ok': True, 'ask': ask, 'spawn': spawn, 'apply': apply_step, 'closeout': closeout}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
