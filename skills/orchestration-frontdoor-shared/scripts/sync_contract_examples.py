#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "scripts" / "run_regression_cases.py"
DEFAULT_EXAMPLES_DIR = ROOT / "examples"


def normalize_target_file(value):
    if not isinstance(value, str):
        return value
    normalized = value.replace('\\', '/')
    if normalized.endswith('/tasks/QUEUE.md') or normalized == 'tasks/QUEUE.md':
        return '<workspace>/tasks/QUEUE.md'
    if normalized.endswith('/tasks/RUNTIME_TASKS.md') or normalized == 'tasks/RUNTIME_TASKS.md':
        return '<workspace>/tasks/RUNTIME_TASKS.md'
    return value


def normalize_result(result):
    cloned = json.loads(json.dumps(result, ensure_ascii=False))
    if 'target_file' in cloned:
        cloned['target_file'] = normalize_target_file(cloned.get('target_file'))
    return cloned


def run_regressions():
    proc = subprocess.run(
        [sys.executable, str(RUNNER)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f'invalid regression runner output: {proc.stdout}\n{proc.stderr}') from exc
    if proc.returncode != 0 or not payload.get('ok'):
        raise RuntimeError(f'regression runner failed: {json.dumps(payload, ensure_ascii=False)}')
    return payload


def build_expected_files(payload):
    case_files = {}
    for case in payload['cases']:
        name = case['name']
        result = normalize_result(case['result'])
        case_files[f'{name}.json'] = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=False) + '\n'

    index = {
        'ok': True,
        'case_count': len(payload['cases']),
        'cases': [
            {
                'name': case['name'],
                'example_file': f"examples/{case['name']}.json",
            }
            for case in payload['cases']
        ],
    }
    case_files['index.json'] = json.dumps(index, ensure_ascii=False, indent=2, sort_keys=False) + '\n'
    return case_files


def read_current_files(examples_dir: Path):
    current = {}
    if not examples_dir.exists():
        return current
    for path in sorted(examples_dir.glob('*.json')):
        current[path.name] = path.read_text(encoding='utf-8')
    return current


def diff_files(expected, current):
    drift = []
    expected_names = set(expected)
    current_names = set(current)

    for name in sorted(expected_names - current_names):
        drift.append({'file': name, 'status': 'missing'})
    for name in sorted(current_names - expected_names):
        drift.append({'file': name, 'status': 'unexpected'})
    for name in sorted(expected_names & current_names):
        if expected[name] != current[name]:
            drift.append({'file': name, 'status': 'mismatch'})
    return drift


def refresh_examples(examples_dir: Path, expected):
    examples_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, content in expected.items():
        path = examples_dir / name
        path.write_text(content, encoding='utf-8')
        written.append(name)
    stale = sorted(p.name for p in examples_dir.glob('*.json') if p.name not in expected)
    return written, stale


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--refresh', action='store_true', help='Regenerate examples from current regression output')
    mode.add_argument('--check', action='store_true', help='Compare current examples against normalized regression output')
    parser.add_argument('--examples-dir', default=str(DEFAULT_EXAMPLES_DIR), help='Override examples directory')
    args = parser.parse_args()

    examples_dir = Path(args.examples_dir).resolve()
    payload = run_regressions()
    expected = build_expected_files(payload)
    current = read_current_files(examples_dir)

    if args.check:
        drift = diff_files(expected, current)
        result = {
            'ok': not drift,
            'mode': 'check',
            'case_count': payload['case_count'],
            'examples_dir': str(examples_dir),
            'drift': drift,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if drift:
            sys.exit(1)
        return

    written, stale = refresh_examples(examples_dir, expected)
    result = {
        'ok': True,
        'mode': 'refresh',
        'case_count': payload['case_count'],
        'examples_dir': str(examples_dir),
        'written': written,
        'stale_examples': stale,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
