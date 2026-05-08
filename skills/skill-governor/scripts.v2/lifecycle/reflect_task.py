#!/usr/bin/env python3
import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'
TRAJECTORY_REFLECT = Path('/root/.openclaw/skills/brain-maintenance/scripts/trajectory_reflect.py')

FAILURE_TAXONOMY = {
    'model_chain_fault': ['insufficient_balance', 'no available accounts', 'unauthorized', '401', '429', 'rate limit', 'model_not_found', 'fallback 链', 'stale session', '旧配置'],
    'skill_fault': ['skill', 'wrong skill', '参数不对', '使用不当', 'capability mismatch'],
    'routing_fault': ['route', 'routing', 'template mismatch', '选错', 'misroute', 'wrong template'],
    'tool_fault': ['timeout', 'gateway', 'network', 'api', '429', 'tool error', 'provider', 'connection'],
    'delivery_fault': ['delivery', 'doc_url', '文档创建失败', '发送失败', 'last mile', '交付失败'],
    'requirement_ambiguity': ['ambiguous', 'unclear', '不清楚', '需求不明', 'missing requirement', '待确认'],
    'process_fault': ['skipped plan', 'skipped verification', 'premature completion', '未验证', '未计划', '提前宣称完成'],
}


def load_ledger(ledger_path: Path):
    if not ledger_path.exists():
        return []
    rows = []
    for line in ledger_path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def load_trajectory_summary(agent: str, days: int):
    if not TRAJECTORY_REFLECT.exists():
        return None
    try:
        out = subprocess.check_output([
            'python3', str(TRAJECTORY_REFLECT), '--days', str(days), '--agent', agent, '--output-json'
        ], text=True)
        return json.loads(out)
    except Exception as exc:
        return {'error': str(exc)}


def infer_fault_type(row: dict):
    if row.get('success'):
        return None
    if not row.get('planned', True):
        return 'process_fault'
    if row.get('success') and (not row.get('verified', True) or not row.get('delivered', True)):
        return 'process_fault'
    explicit = row.get('fault_type')
    if explicit:
        return explicit
    haystack = ' '.join(
        str(x) for x in [row.get('failure_mode', ''), row.get('error_text', ''), row.get('notes', ''), row.get('reason', '')] if x
    ).lower()
    if row.get('delivery_failed'):
        return 'delivery_fault'
    if row.get('tool_error'):
        return 'tool_fault'
    for fault_type, patterns in FAILURE_TAXONOMY.items():
        for pat in patterns:
            if pat.lower() in haystack:
                return fault_type
    if row.get('selected_skills'):
        return 'skill_fault'
    return 'unknown_fault'


def reflect(data_dir: Path, trajectory_agent: str = 'tech-explorer-agent', trajectory_days: int = 3):
    ledger = data_dir / 'execution-ledger.jsonl'
    template_stats = data_dir / 'template-stats.json'
    routing_memory = data_dir / 'routing-memory.json'
    promotion_queue = data_dir / 'promotion-queue.jsonl'

    rows = load_ledger(ledger)
    stats = defaultdict(lambda: {
        'runs': 0, 'success': 0, 'failure': 0,
        'success_classes': defaultdict(int),
        'result_class_success': defaultdict(int),
        'result_class_failure': defaultdict(int),
        'skills': defaultdict(int), 'failure_modes': defaultdict(int), 'fault_types': defaultdict(int),
        'planned_ok': 0, 'verified_ok': 0, 'delivered_ok': 0,
        'stale_session_runs': 0,
        'config_epochs': defaultdict(int),
    })
    for row in rows:
        tpl = row.get('selected_template') or row.get('task_type') or 'unknown'
        bucket = stats[tpl]
        bucket['runs'] += 1
        if row.get('success'):
            bucket['success'] += 1
        else:
            bucket['failure'] += 1
        result_class = row.get('result_class', 'unspecified')
        bucket['success_classes'][result_class] += 1
        if row.get('success'):
            bucket['result_class_success'][result_class] += 1
        else:
            bucket['result_class_failure'][result_class] += 1
        if row.get('planned', False):
            bucket['planned_ok'] += 1
        if row.get('verified', False):
            bucket['verified_ok'] += 1
        if row.get('delivered', False):
            bucket['delivered_ok'] += 1
        if row.get('stale_session'):
            bucket['stale_session_runs'] += 1
        if row.get('config_epoch'):
            bucket['config_epochs'][row['config_epoch']] += 1
        for skill in row.get('selected_skills', []):
            bucket['skills'][skill] += 1
        fm = row.get('failure_mode')
        if fm:
            bucket['failure_modes'][fm] += 1
        ft = infer_fault_type(row)
        if ft:
            bucket['fault_types'][ft] += 1

    materialized = {}
    for tpl, item in stats.items():
        runs = item['runs'] or 1
        materialized[tpl] = {
            'runs': item['runs'],
            'success': item['success'],
            'failure': item['failure'],
            'success_rate': round(item['success'] / runs, 4),
            'plan_rate': round(item['planned_ok'] / runs, 4),
            'verify_rate': round(item['verified_ok'] / runs, 4),
            'delivery_rate': round(item['delivered_ok'] / runs, 4),
            'success_classes': dict(sorted(item['success_classes'].items(), key=lambda x: x[1], reverse=True)),
            'result_class_success': dict(sorted(item['result_class_success'].items(), key=lambda x: x[1], reverse=True)),
            'result_class_failure': dict(sorted(item['result_class_failure'].items(), key=lambda x: x[1], reverse=True)),
            'stale_session_runs': item['stale_session_runs'],
            'config_epochs': dict(sorted(item['config_epochs'].items(), key=lambda x: x[1], reverse=True)),
            'top_skills': dict(sorted(item['skills'].items(), key=lambda x: x[1], reverse=True)),
            'failure_modes': dict(sorted(item['failure_modes'].items(), key=lambda x: x[1], reverse=True)),
            'fault_types': dict(sorted(item['fault_types'].items(), key=lambda x: x[1], reverse=True)),
        }
    template_stats.write_text(json.dumps(materialized, ensure_ascii=False, indent=2), encoding='utf-8')

    trajectory = load_trajectory_summary(trajectory_agent, trajectory_days)
    routing_memory_payload = {
        'generated_from_runs': len(rows),
        'templates': materialized,
        'reflection_version': 'phase5+',
        'trajectory': trajectory,
        'note': 'Phase5+ routing memory includes result_class / config_epoch / stale_session and planned/verified/delivered.'
    }
    routing_memory.write_text(json.dumps(routing_memory_payload, ensure_ascii=False, indent=2), encoding='utf-8')

    with promotion_queue.open('w', encoding='utf-8') as f:
        for tpl, item in materialized.items():
            if item['runs'] >= 3 and item['success_rate'] >= 0.67:
                f.write(json.dumps({'template': tpl, 'candidate': 'stable_pattern', 'evidence': item}, ensure_ascii=False) + '\n')
            top_fault = next(iter(item['fault_types']), None)
            if top_fault in {'routing_fault', 'delivery_fault', 'process_fault'} and item['fault_types'].get(top_fault, 0) >= 1:
                f.write(json.dumps({'template': tpl, 'candidate': 'needs_governor_attention', 'fault_type': top_fault, 'evidence': item}, ensure_ascii=False) + '\n')

    return {'runs': len(rows), 'templates': materialized, 'trajectory': trajectory}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA), help='override data dir for testing')
    parser.add_argument('--trajectory-agent', default='tech-explorer-agent')
    parser.add_argument('--trajectory-days', type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(reflect(Path(args.data_dir).resolve(), args.trajectory_agent, args.trajectory_days), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
