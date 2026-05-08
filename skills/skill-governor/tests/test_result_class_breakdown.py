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
        rows = [
            {
                'task_type': 'workflow_structuring',
                'selected_template': 'workflow_structuring',
                'selected_skills': ['skill-governor'],
                'success': True,
                'planned': True,
                'verified': True,
                'delivered': True,
                'result_class': 'live',
                'source_input': 'live path',
            },
            {
                'task_type': 'workflow_structuring',
                'selected_template': 'workflow_structuring',
                'selected_skills': ['skill-governor'],
                'success': True,
                'planned': True,
                'verified': True,
                'delivered': True,
                'result_class': 'replay',
                'source_input': 'replay path',
            },
            {
                'task_type': 'workflow_structuring',
                'selected_template': 'workflow_structuring',
                'selected_skills': ['skill-governor'],
                'success': False,
                'planned': True,
                'verified': False,
                'delivered': False,
                'result_class': 'retrospective',
                'failure_mode': 'needs review',
                'source_input': 'retro path',
            },
        ]
        for row in rows:
            run_json(['python3', str(SCRIPTS / 'record_execution.py'), '--data-dir', str(data_dir), json.dumps(row, ensure_ascii=False)])

        reflect = run_json(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-days', '1'])
        wf = reflect['templates']['workflow_structuring']
        assert wf['result_class_success']['live'] == 1, wf
        assert wf['result_class_success']['replay'] == 1, wf
        assert wf['result_class_failure']['retrospective'] == 1, wf
        assert wf['success_classes']['live'] == 1, wf
        assert wf['success_classes']['replay'] == 1, wf
        assert wf['success_classes']['retrospective'] == 1, wf

    print(json.dumps({'ok': True, 'workflow_structuring': wf}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
