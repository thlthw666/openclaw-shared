#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_jsonl(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            continue
    return rows


def build_batch(rows, limit: int = 20):
    picked = []
    for row in reversed(rows):
        if not row.get('context_snip_candidate'):
            continue
        picked.append({
            'task_id': row.get('task_id'),
            'input_hash': row.get('input_hash'),
            'task_type': row.get('task_type') or row.get('selected_template'),
            'timestamp': row.get('timestamp'),
            'notes': row.get('notes'),
            'safe_to_snip': bool(row.get('verified') and row.get('delivered')),
            'snip_reason': 'verified+delivered closeout' if row.get('verified') and row.get('delivered') else 'candidate_only'
        })
        if len(picked) >= limit:
            break
    return {
        'batch_size': len(picked),
        'items': list(reversed(picked)),
        'note': 'This runner does not delete context; it prepares a safe snip batch for later execution or review.'
    }


def main():
    ap = argparse.ArgumentParser(description='Batch-scan execution ledger for context snip candidates.')
    ap.add_argument('--ledger', required=True)
    ap.add_argument('--limit', type=int, default=20)
    args = ap.parse_args()
    rows = load_jsonl(Path(args.ledger).resolve())
    print(json.dumps(build_batch(rows, args.limit), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
