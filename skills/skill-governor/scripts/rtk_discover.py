#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / 'data' / 'rtk_rules.json'
BENCH_PATH = ROOT / 'data' / 'rtk-proxy-benchmark.json'
OUT = ROOT / 'data' / 'rtk-discover.json'


def main():
    rules = json.loads(RULES_PATH.read_text(encoding='utf-8')) if RULES_PATH.exists() else []
    bench = json.loads(BENCH_PATH.read_text(encoding='utf-8')) if BENCH_PATH.exists() else {}
    seen_modes = {r.get('mode') for r in bench.get('results', [])}
    covered = []
    missing = []
    for rule in rules:
        item = {
            'name': rule['name'],
            'category': rule['category'],
            'mode': rule['mode'],
            'savings_pct_hint': rule['savings_pct_hint'],
        }
        if rule['mode'] in seen_modes:
            covered.append(item)
        else:
            missing.append(item)
    payload = {
        'covered': covered,
        'missing': missing,
        'covered_count': len(covered),
        'missing_count': len(missing),
        'note': 'RTK-style discover view: which registered command classes already have benchmark coverage.'
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
