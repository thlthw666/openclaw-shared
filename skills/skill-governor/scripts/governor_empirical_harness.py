#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
REPORTS = Path('/root/.openclaw/workspace-tech-explorer-agent/reports/governor')


def load(path):
    if not path.exists():
        return None
    text = path.read_text()
    try:
        return json.loads(text)
    except Exception:
        return text


def main():
    out = {
        'empirical_harness_version': 'governor-empirical-harness-v1',
        'discoverability': {
            'note': 'same-turn hot swap is unsupported; next-turn activation is the valid contract',
            'evidence': str(REPORTS / '2026-04-17-governor-gateway-skill-and-token-review.md'),
        },
        'runtime_binding': {
            'formal_package_test_present': (ROOT / 'tests' / 'test_governor_formal_runtime_package.mjs').exists(),
            'runtime_contract_present': (ROOT / 'references' / 'runtime-implementation-contract.md').exists(),
            'formal_package_ref_present': (ROOT / 'references' / 'runtime-formal-package.md').exists(),
        },
        'policy_release': {
            'candidate_exists': (DATA / 'rtk_rules.candidate.json').exists(),
            'next_exists': (DATA / 'rtk_rules.next.json').exists(),
            'promoted_exists': (DATA / 'rtk_rules.promoted.json').exists(),
            'audit_exists': (DATA / 'rtk_rule_promotions.jsonl').exists(),
        },
        'template_coverage': load(DATA / 'template-coverage-fixtures.json'),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
