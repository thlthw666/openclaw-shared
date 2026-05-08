#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text())


def count_negative_applied(log_path: Path, since_prefix: str = ''):
    if not log_path.exists():
        return 0
    total = 0
    for line in log_path.read_text().splitlines():
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if since_prefix and str(obj.get('ts', '')) < since_prefix:
            continue
        if obj.get('event') == 'tool_result_persist_applied' and float(obj.get('savings', 0) or 0) < 0:
            total += 1
    return total


def main():
    ap = argparse.ArgumentParser(description='Governor Level A dashboard')
    ap.add_argument('--data-dir', default=str(DATA))
    ap.add_argument('--log', default='/root/.openclaw/logs/rtk-governor-pilot.jsonl')
    ap.add_argument('--since', default='2026-04-17T09:27:03Z')
    ap.add_argument('--output', default='')
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    template_stats = load_json(data_dir / 'template-stats.json', {})
    coverage = load_json(data_dir / 'template-coverage-fixtures.json', {})
    negative_applied = count_negative_applied(Path(args.log), args.since)

    complex_templates = ['incident_diagnosis', 'doc_delivery', 'workflow_structuring', 'bitable_design']
    template_coverage = {tpl: template_stats.get(tpl, {'runs': 0, 'success_rate': 0}) for tpl in complex_templates}

    lines = []
    lines.append('# Governor Level A Dashboard')
    lines.append('')
    lines.append(f'- Since: `{args.since}`')
    lines.append('')
    lines.append('## Template Coverage')
    lines.append('')
    for tpl, stats in template_coverage.items():
        lines.append(f"- `{tpl}`: runs=`{stats.get('runs', 0)}` success_rate=`{stats.get('success_rate', 0)}`")
    lines.append('')
    lines.append('## Template Harness Match Rates')
    lines.append('')
    for tpl, stats in coverage.get('totals', {}).items():
        lines.append(f"- `{tpl}`: cases=`{stats.get('cases')}` matched=`{stats.get('matched')}` match_rate=`{stats.get('match_rate')}`")
    lines.append('')
    lines.append('## Exec Health')
    lines.append('')
    lines.append(f'- negative applied count: **{negative_applied}**')
    lines.append('')
    lines.append('## Closeout Rule')
    lines.append('')
    lines.append('- 复杂任务默认要求 planned / verified / delivered = true 才算闭环')
    text = '\n'.join(lines) + '\n'
    if args.output:
        out = Path(args.output)
        out.write_text(text)
        print(str(out))
    else:
        print(text)


if __name__ == '__main__':
    main()
