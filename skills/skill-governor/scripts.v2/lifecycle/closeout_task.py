#!/usr/bin/env python3
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RECORD = ROOT / 'scripts' / 'record_execution.py'
REFLECT = ROOT / 'scripts' / 'reflect_task.py'


def main():
    ap = argparse.ArgumentParser(description='Close out a Governor task with planned/verified/delivered defaults and trigger reflection.')
    ap.add_argument('--task-type', required=True)
    ap.add_argument('--template', required=True)
    ap.add_argument('--source-input', required=True)
    ap.add_argument('--skills', nargs='*', default=[])
    ap.add_argument('--notes', default='')
    ap.add_argument('--success', action='store_true')
    ap.add_argument('--data-dir', default=str(DATA))
    args = ap.parse_args()

    payload = {
        'task_type': args.task_type,
        'selected_template': args.template,
        'selected_skills': args.skills,
        'success': args.success,
        'planned': True,
        'verified': True,
        'delivered': True,
        'phase_count': 4,
        'source_input': args.source_input,
        'notes': args.notes,
    }
    data_dir = Path(args.data_dir)
    subprocess.check_call(['python3', str(RECORD), '--data-dir', str(data_dir), json.dumps(payload, ensure_ascii=False)])
    reflect_out = subprocess.check_output(['python3', str(REFLECT), '--data-dir', str(data_dir)], text=True)
    print(json.dumps({'recorded': payload, 'reflect': json.loads(reflect_out)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
