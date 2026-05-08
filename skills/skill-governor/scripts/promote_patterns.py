#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
PROMOTION_QUEUE = DATA / 'promotion-queue.jsonl'


def main():
    if not PROMOTION_QUEUE.exists():
        print(json.dumps({'promotions': []}, ensure_ascii=False, indent=2))
        return
    rows = [json.loads(line) for line in PROMOTION_QUEUE.read_text(encoding='utf-8').splitlines() if line.strip()]
    print(json.dumps({'promotions': rows, 'note': 'MVP stub: manual review required before promoting to brain/shared-memory/evolution.json'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
