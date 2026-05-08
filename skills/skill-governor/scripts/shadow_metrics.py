#!/usr/bin/env python3
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def load_jsonl(path: Path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def derive_hash(row: dict, text_key: str = 'source_input'):
    if row.get('input_hash'):
        return row['input_hash'], 'explicit'
    if row.get('source_input_hash'):
        return row['source_input_hash'], 'source_input_hash'
    if row.get(text_key):
        return stable_hash(str(row[text_key])), 'derived'
    return None, 'missing'


def build_metrics(shadow_rows, ledger_rows):
    gate_modes = Counter()
    templates = Counter()
    shadow_by_hash = defaultdict(list)
    shadow_by_run = defaultdict(list)
    shadow_by_task = defaultdict(list)
    multi_shadow_hashes = 0

    for row in shadow_rows:
        gate_modes[row.get('gate', {}).get('mode', 'unknown')] += 1
        route = row.get('route') or {}
        if route.get('template'):
            templates[route['template']] += 1
        h, _ = derive_hash(row, text_key='input')
        if h:
            shadow_by_hash[h].append(row)
        if row.get('run_id'):
            shadow_by_run[row['run_id']].append(row)
        if row.get('task_id'):
            shadow_by_task[row['task_id']].append(row)

    multi_shadow_hashes = sum(1 for rows in shadow_by_hash.values() if len(rows) > 1)

    aligned = 0
    mismatched = 0
    missing_join = 0
    joinable_ledger_runs = 0
    derived_ledger_hashes = 0
    comparisons = []

    for row in ledger_rows:
        input_hash, method = derive_hash(row, text_key='source_input')
        candidates = []
        join_kind = None
        if row.get('run_id') and shadow_by_run.get(row['run_id']):
            candidates = shadow_by_run[row['run_id']]
            join_kind = 'run_id'
        elif row.get('task_id') and shadow_by_task.get(row['task_id']):
            candidates = shadow_by_task[row['task_id']]
            join_kind = 'task_id'
        elif input_hash and shadow_by_hash.get(input_hash):
            candidates = shadow_by_hash[input_hash]
            join_kind = method
        elif not input_hash:
            missing_join += 1
            continue

        if not input_hash and not row.get('run_id') and not row.get('task_id'):
            missing_join += 1
            continue

        joinable_ledger_runs += 1
        if method in {'derived', 'source_input_hash'}:
            derived_ledger_hashes += 1

        if not candidates:
            missing_join += 1
            continue

        shadow = candidates[-1]
        shadow_tpl = ((shadow.get('route') or {}).get('template'))
        actual_tpl = row.get('selected_template') or row.get('task_type')
        agree = shadow_tpl == actual_tpl
        if agree:
            aligned += 1
        else:
            mismatched += 1
        comparisons.append({
            'input_hash': input_hash,
            'run_id': row.get('run_id'),
            'task_id': row.get('task_id'),
            'join_method': join_kind,
            'shadow_template': shadow_tpl,
            'actual_template': actual_tpl,
            'agree': agree,
        })

    total_joined = aligned + mismatched
    return {
        'shadow_runs': len(shadow_rows),
        'ledger_runs': len(ledger_rows),
        'shadow_records_with_hash': sum(1 for rows in shadow_by_hash.values() if rows),
        'ledger_joinable_runs': joinable_ledger_runs,
        'derived_ledger_hashes': derived_ledger_hashes,
        'multi_shadow_hashes': multi_shadow_hashes,
        'gate_modes': dict(gate_modes),
        'shadow_templates': dict(templates),
        'joined_comparisons': total_joined,
        'alignment': {
            'aligned': aligned,
            'mismatched': mismatched,
            'missing_join': missing_join,
            'alignment_rate': round(aligned / total_joined, 4) if total_joined else None,
            'join_coverage_rate': round(total_joined / joinable_ledger_runs, 4) if joinable_ledger_runs else None,
        },
        'comparisons': comparisons,
        'note': 'Phase3+ metrics compare shadow recommendations against ledger rows with run_id/task_id/input_hash/source_input_hash joins.'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA), help='override data dir for testing or stress runs')
    parser.add_argument('--out', default=None, help='optional output path override')
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    shadow_rows = load_jsonl(data_dir / 'shadow-decisions.jsonl')
    ledger_rows = load_jsonl(data_dir / 'execution-ledger.jsonl')
    metrics = build_metrics(shadow_rows, ledger_rows)

    out_path = Path(args.out).resolve() if args.out else data_dir / 'shadow-metrics.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
