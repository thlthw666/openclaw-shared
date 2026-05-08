#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding='utf-8'))


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def apply(batch_path: Path, applied_path: Path):
    batch = load_json(batch_path, {'items': []})
    applied = load_json(applied_path, {'applied': [], 'closeout_state': 'pending'})
    existing = {item['task_id'] for item in applied.get('applied', [])}

    newly_applied = []
    for item in batch.get('items', []):
        if not item.get('safe_to_snip'):
            continue
        if item.get('task_id') in existing:
            continue
        newly_applied.append({
            'task_id': item.get('task_id'),
            'input_hash': item.get('input_hash'),
            'timestamp': item.get('timestamp'),
            'snip_reason': item.get('snip_reason'),
            'applied': True
        })

    applied.setdefault('applied', [])
    applied['applied'].extend(newly_applied)
    applied['closeout_state'] = 'runtime_closeout_ready' if applied['applied'] else 'pending'
    save_json(applied_path, applied)
    return {
        'newly_applied_count': len(newly_applied),
        'newly_applied': newly_applied,
        'applied_ledger_path': str(applied_path),
        'closeout_state': applied['closeout_state'],
        'note': 'This runner records safe snip applications and promotes closeout_state when safe items were applied.'
    }


def main():
    ap = argparse.ArgumentParser(description='Apply safe snip batch into applied ledger.')
    ap.add_argument('--batch', required=True)
    ap.add_argument('--applied-ledger', required=True)
    args = ap.parse_args()
    result = apply(Path(args.batch).resolve(), Path(args.applied_ledger).resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
