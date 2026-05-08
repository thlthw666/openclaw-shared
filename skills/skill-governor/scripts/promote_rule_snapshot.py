#!/usr/bin/env python3
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
CURRENT = DATA / 'rtk_rules.json'
NEXT = DATA / 'rtk_rules.next.json'
PROMOTED = DATA / 'rtk_rules.promoted.json'
AUDIT = DATA / 'rtk_rule_promotions.jsonl'
BACKUP_DIR = DATA / 'snapshots'


def now_tag():
    return datetime.now().strftime('%Y%m%dT%H%M%S')


def main():
    ap = argparse.ArgumentParser(description='Promote next RTK rules into promoted/current snapshot with audit trail.')
    ap.add_argument('--current', default=str(CURRENT))
    ap.add_argument('--next', dest='next_path', default=str(NEXT))
    ap.add_argument('--promoted', default=str(PROMOTED))
    ap.add_argument('--audit', default=str(AUDIT))
    ap.add_argument('--backup-dir', default=str(BACKUP_DIR))
    ap.add_argument('--promote-current', action='store_true', help='also overwrite current rules file after backup')
    args = ap.parse_args()

    current = Path(args.current)
    next_path = Path(args.next_path)
    promoted = Path(args.promoted)
    audit = Path(args.audit)
    backup_dir = Path(args.backup_dir)

    current_rules = json.loads(current.read_text()) if current.exists() else []
    next_rules = json.loads(next_path.read_text())

    backup_dir.mkdir(parents=True, exist_ok=True)
    tag = now_tag()
    current_backup = backup_dir / f'rtk_rules.current.{tag}.json'
    current_backup.write_text(json.dumps(current_rules, ensure_ascii=False, indent=2))

    promoted.write_text(json.dumps(next_rules, ensure_ascii=False, indent=2))

    event = {
        'ts': tag,
        'action': 'promote_rule_snapshot',
        'current_backup': str(current_backup),
        'source_next': str(next_path),
        'promoted_output': str(promoted),
        'promote_current': args.promote_current,
        'accepted_modes': [r.get('mode') for r in next_rules if r.get('policy_state') == 'accepted'],
    }
    with audit.open('a', encoding='utf-8') as f:
        f.write(json.dumps(event, ensure_ascii=False) + '\n')

    if args.promote_current:
        current.write_text(json.dumps(next_rules, ensure_ascii=False, indent=2))

    print(json.dumps(event, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
