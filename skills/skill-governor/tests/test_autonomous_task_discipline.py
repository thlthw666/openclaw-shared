#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)
        result = run_json([
            'python3', str(SCRIPTS / 'governor_execution_chain.py'),
            '--task', '继续推进共享知识治理基线接入',
            '--command', 'git status --short',
            '--cwd', str(ROOT.parents[1]),
            '--data-dir', str(data_dir),
            '--success'
        ])
        row = result['ledger_row']
        assert row['task_type'] == 'autonomous_task', row
        assert row['planned'] is True, row
        assert row['verified'] is True, row
        assert row['delivered'] is True, row
        assert row['result_class'] == 'retrospective', row

        reflect = run_json(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-days', '1'])
        auto = reflect['templates']['autonomous_task']
        assert auto['plan_rate'] == 1.0, auto
        assert auto['verify_rate'] == 1.0, auto
        assert auto['delivery_rate'] == 1.0, auto
        assert auto['result_class_success']['retrospective'] == 1, auto

    print(json.dumps({'ok': True, 'ledger_row': row, 'autonomous_task': auto}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
