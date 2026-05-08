#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CANDIDATE = ROOT / 'data' / 'rtk_rules.candidate.json'
DEFAULT_RULES = ROOT / 'data' / 'rtk_rules.json'


def accept_policy(row):
    policy = row.get('recommended_policy', 'observe')
    applied_count = int(row.get('applied_count', 0) or 0)
    applied_avg = row.get('applied_avg_savings')
    bypassed_count = int(row.get('bypassed_count', 0) or 0)
    if policy == 'prefer_apply' and applied_count >= 3 and applied_avg is not None and float(applied_avg) >= 0.8:
        return True
    if policy == 'prefer_bypass' and bypassed_count >= 1 and applied_count == 0:
        return True
    if policy == 'keep_skip':
        return True
    return False


def main():
    ap = argparse.ArgumentParser(description='Apply accepted rule snapshot policies into rtk_rules.json')
    ap.add_argument('--candidate', default=str(DEFAULT_CANDIDATE))
    ap.add_argument('--rules', default=str(DEFAULT_RULES))
    ap.add_argument('--output', default='')
    args = ap.parse_args()

    candidate = json.loads(Path(args.candidate).read_text())
    accepted = []
    next_rules = []
    for row in candidate:
        rule = dict(row)
        if accept_policy(row):
            rule['policy_state'] = 'accepted'
            accepted.append({'mode': row.get('mode'), 'recommended_policy': row.get('recommended_policy')})
        else:
            rule['policy_state'] = 'observe_only'
            rule['recommended_policy'] = 'observe'
        next_rules.append(rule)

    out = Path(args.output) if args.output else Path(args.rules)
    out.write_text(json.dumps(next_rules, ensure_ascii=False, indent=2))
    print(json.dumps({'output': str(out), 'accepted': accepted, 'accepted_count': len(accepted)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
