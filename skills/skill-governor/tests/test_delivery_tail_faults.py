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
            'task_type': 'doc_delivery',
            'selected_template': 'doc_delivery',
            'selected_skills': ['skill-governor'],
            'success': False,
            'planned': True,
            'verified': False,
            'delivered': False,
            'failure_mode': 'doc_url missing',
            'notes': 'last mile delivery failure; premature completion avoided',
            'result_class': 'live',
        }
        run_json(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps(row, ensure_ascii=False)])
        reflect = run_json(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-days', '1'])
        doc = reflect['templates']['doc_delivery']
        assert doc['fault_types']['delivery_fault'] >= 1, doc
    print(json.dumps({'ok': True, 'doc_delivery': doc}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
