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
        row = {
            'task_type': 'ops_change',
            'selected_template': 'ops_change',
            'selected_skills': ['skill-governor'],
            'success': False,
            'planned': True,
            'verified': False,
            'delivered': False,
            'failure_mode': 'No available accounts: no available accounts',
            'notes': 'fallback 链连续失效; stale session suspected',
            'result_class': 'live',
        }
        run_json(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps(row, ensure_ascii=False)])
        reflect = run_json(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-days', '1'])
        ops = reflect['templates']['ops_change']
        assert ops['fault_types']['model_chain_fault'] >= 1, ops
    print(json.dumps({'ok': True, 'ops_change': ops}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
