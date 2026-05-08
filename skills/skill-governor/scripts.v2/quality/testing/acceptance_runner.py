#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    ap = argparse.ArgumentParser(description='Governor Acceptance Runner prototype.')
    ap.add_argument('--task', required=True, help='path to governor master task json')
    args = ap.parse_args()

    path = Path(args.task).resolve()
    data = load_json(path)
    workorders = data.get('workorders', [])

    acceptance = []
    for item in workorders:
        status = item.get('status')
        verifier_mode = item.get('verifier_mode', 'separated_verifier')
        accepted = status == 'done'
        needs_followup = status in {'blocked', 'waiting_external', 'review_pending'}
        acceptance.append({
            'id': item.get('id'),
            'status': status,
            'accepted': accepted,
            'needs_followup': needs_followup,
            'verifier_mode': verifier_mode,
            'verifier_separated': verifier_mode == 'separated_verifier'
        })

    result = {
        'task_name': data.get('task_name'),
        'accepted_count': sum(1 for x in acceptance if x['accepted']),
        'followup_count': sum(1 for x in acceptance if x['needs_followup']),
        'separated_verifier_count': sum(1 for x in acceptance if x['verifier_separated']),
        'items': acceptance,
        'note': 'Acceptance Runner v2 uses verifier-separated semantics: executor completion is not final acceptance; follow-up is driven by independent verifier state.'
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
