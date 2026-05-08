#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
REPORTS = Path('/root/.openclaw/workspace-tech-explorer-agent/reports/governor')


def exists(path: Path):
    return path.exists()


def score_bool(v):
    return 1 if v else 0


def load_json(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description='Formal acceptance harness for Governor.')
    ap.add_argument('--output-json', default='')
    ap.add_argument('--output-md', default='')
    args = ap.parse_args()

    template_cov = load_json(DATA / 'template-coverage-fixtures.json') or {}
    totals = template_cov.get('totals', {})
    template_ok = all((row.get('match_rate', 0) >= 0.8) for row in totals.values()) if totals else False

    runtime_binding = {
        'formal_package_test_present': exists(ROOT / 'tests' / 'test_governor_formal_runtime_package.mjs'),
        'runtime_contract_present': exists(ROOT / 'references' / 'runtime-implementation-contract.md'),
        'formal_package_ref_present': exists(ROOT / 'references' / 'runtime-formal-package.md'),
        'runtime_result_report_present': exists(REPORTS / '2026-04-17-governor-runtime-formalization-result.md'),
    }
    runtime_ok = all(runtime_binding.values())

    policy_release = {
        'candidate_exists': exists(DATA / 'rtk_rules.candidate.json'),
        'next_exists': exists(DATA / 'rtk_rules.next.json'),
        'promoted_exists': exists(DATA / 'rtk_rules.promoted.json'),
        'current_exists': exists(DATA / 'rtk_rules.json'),
        'audit_exists': exists(DATA / 'rtk_rule_promotions.jsonl'),
    }
    policy_ok = all(policy_release.values())

    live_runtime_path = {
        'plugin_log_present': exists(Path('/root/.openclaw/logs/rtk-governor-pilot.jsonl')),
        'runtime_gap_report_present': exists(REPORTS / '2026-04-17-governor-runtime-path-gaps.md'),
    }
    live_runtime_ok = all(live_runtime_path.values())

    discoverability = {
        'same_turn_hot_swap_unsupported': True,
        'next_turn_contract_report_present': exists(REPORTS / '2026-04-17-governor-gateway-skill-and-token-review.md'),
    }
    discoverability_ok = all(discoverability.values())

    dimensions = {
        'discoverability': {'ok': discoverability_ok, 'details': discoverability},
        'runtime_binding': {'ok': runtime_ok, 'details': runtime_binding},
        'policy_release': {'ok': policy_ok, 'details': policy_release},
        'live_runtime_path': {'ok': live_runtime_ok, 'details': live_runtime_path},
        'template_acceptance': {'ok': template_ok, 'details': totals},
    }

    score = sum(score_bool(v['ok']) for v in dimensions.values())
    result = {
        'acceptance_harness_version': 'governor-acceptance-harness-v1',
        'overall_ok': score == len(dimensions),
        'score': score,
        'max_score': len(dimensions),
        'dimensions': dimensions,
        'critical_blockers': [k for k, v in dimensions.items() if not v['ok']],
    }

    if args.output_json:
        Path(args.output_json).write_text(json.dumps(result, ensure_ascii=False, indent=2))
    if args.output_md:
        lines = ['# Governor Acceptance Report', '']
        lines.append(f"- overall_ok: **{result['overall_ok']}**")
        lines.append(f"- score: **{result['score']}/{result['max_score']}**")
        lines.append('')
        lines.append('## Dimensions')
        lines.append('')
        for name, row in dimensions.items():
            lines.append(f"- `{name}`: ok=`{row['ok']}`")
        lines.append('')
        lines.append('## Critical Blockers')
        lines.append('')
        if result['critical_blockers']:
            for b in result['critical_blockers']:
                lines.append(f'- `{b}`')
        else:
            lines.append('- (none)')
        Path(args.output_md).write_text('\n'.join(lines) + '\n')

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
