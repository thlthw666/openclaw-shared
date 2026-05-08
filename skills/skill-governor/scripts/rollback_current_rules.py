#!/usr/bin/env python3
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
CURRENT = DATA / 'rtk_rules.json'
AUDIT = DATA / 'rtk_rule_promotions.jsonl'


def now_tag():
    return datetime.now().strftime('%Y%m%dT%H%M%S')


def main():
    ap = argparse.ArgumentParser(description='Rollback current RTK rules from a backup snapshot.')
    ap.add_argument('--backup', required=True)
    ap.add_argument('--current', default=str(CURRENT))
    ap.add_argument('--audit', default=str(AUDIT))
    args = ap.parse_args()

    backup = Path(args.backup)
    current = Path(args.current)
    audit = Path(args.audit)

    backup_rules = json.loads(backup.read_text())
    current.write_text(json.dumps(backup_rules, ensure_ascii=False, indent=2))

    event = {
        'ts': now_tag(),
        'action': 'rollback_current_rules',
        'backup': str(backup),
        'rolled_back_current': str(current),
    }
    with audit.open('a', encoding='utf-8') as f:
        f.write(json.dumps(event, ensure_ascii=False) + '\n')
    print(json.dumps(event, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
