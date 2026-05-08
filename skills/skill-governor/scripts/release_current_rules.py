#!/usr/bin/env python3
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
CURRENT = DATA / 'rtk_rules.json'
PROMOTED = DATA / 'rtk_rules.promoted.json'
AUDIT = DATA / 'rtk_rule_promotions.jsonl'
BACKUP_DIR = DATA / 'snapshots'


def now_tag():
    return datetime.now().strftime('%Y%m%dT%H%M%S')


def main():
    ap = argparse.ArgumentParser(description='Release promoted RTK rules into current with backup and audit.')
    ap.add_argument('--current', default=str(CURRENT))
    ap.add_argument('--promoted', default=str(PROMOTED))
    ap.add_argument('--audit', default=str(AUDIT))
    ap.add_argument('--backup-dir', default=str(BACKUP_DIR))
    args = ap.parse_args()

    current = Path(args.current)
    promoted = Path(args.promoted)
    audit = Path(args.audit)
    backup_dir = Path(args.backup_dir)

    current_rules = json.loads(current.read_text()) if current.exists() else []
    promoted_rules = json.loads(promoted.read_text())

    backup_dir.mkdir(parents=True, exist_ok=True)
    tag = now_tag()
    backup = backup_dir / f'rtk_rules.release_backup.{tag}.json'
    backup.write_text(json.dumps(current_rules, ensure_ascii=False, indent=2))

    current.write_text(json.dumps(promoted_rules, ensure_ascii=False, indent=2))

    event = {
        'ts': tag,
        'action': 'release_promoted_to_current',
        'backup': str(backup),
        'source_promoted': str(promoted),
        'released_current': str(current),
        'accepted_modes': [r.get('mode') for r in promoted_rules if r.get('policy_state') == 'accepted'],
    }
    with audit.open('a', encoding='utf-8') as f:
        f.write(json.dumps(event, ensure_ascii=False) + '\n')
    print(json.dumps(event, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
