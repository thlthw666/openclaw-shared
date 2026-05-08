#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RULES = ROOT / 'data' / 'rtk_rules.json'
DEFAULT_CONTROL = Path('/root/.openclaw/workspace-tech-explorer-agent/reports/governor/level-b-token-control-plane.json')


def main():
    ap = argparse.ArgumentParser(description='Build candidate RTK rule snapshot from control-plane suggestions.')
    ap.add_argument('--rules', default=str(DEFAULT_RULES))
    ap.add_argument('--control', default=str(DEFAULT_CONTROL))
    ap.add_argument('--output', default=str(ROOT / 'data' / 'rtk_rules.candidate.json'))
    args = ap.parse_args()

    rules = json.loads(Path(args.rules).read_text())
    control = json.loads(Path(args.control).read_text())
    by_mode = {row['mode']: row for row in control.get('suggestions', [])}

    next_rules = []
    for rule in rules:
        mode = rule.get('mode')
        suggestion = by_mode.get(mode, {})
        policy = suggestion.get('recommended_policy', 'observe')
        new_rule = dict(rule)
        new_rule['recommended_policy'] = policy
        new_rule['applied_count'] = suggestion.get('applied_count', 0)
        new_rule['applied_avg_savings'] = suggestion.get('applied_avg_savings')
        new_rule['bypassed_count'] = suggestion.get('bypassed_count', 0)
        new_rule['skipped_count'] = suggestion.get('skipped_count', 0)
        next_rules.append(new_rule)

    out = Path(args.output)
    out.write_text(json.dumps(next_rules, ensure_ascii=False, indent=2))
    print(str(out))


if __name__ == '__main__':
    main()
