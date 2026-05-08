#!/usr/bin/env python3
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'


def load_jsonl(path: Path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def prepare_candidates(data_dir: Path):
    promotions = load_jsonl(data_dir / 'promotion-queue.jsonl')
    routing_memory = json.loads((data_dir / 'routing-memory.json').read_text(encoding='utf-8')) if (data_dir / 'routing-memory.json').exists() else {}
    templates = routing_memory.get('templates', {})

    candidates = []
    for template, stats in templates.items():
        top_skills = list((stats.get('top_skills') or {}).keys())
        for skill_name in top_skills:
            candidates.append({
                'target_skill': skill_name,
                'source_template': template,
                'source': 'routing_memory_phase3',
                'payload': {
                    'contexts': [f'{template}: success_rate={stats.get("success_rate")}'],
                    'fixes': [f'{template}: top fault types={list((stats.get("fault_types") or {}).keys())[:2]}'],
                    'preferences': [f'{template}: prefer skill {skill_name} when template matches'],
                }
            })

    for promo in promotions:
        candidates.append({
            'target_skill': 'skill-governor',
            'source_template': promo.get('template'),
            'source': 'promotion_queue_phase3',
            'payload': {
                'contexts': [f'promotion candidate: {promo.get("candidate")}'],
                'fixes': [f'watch {promo.get("fault_type")}' ] if promo.get('fault_type') else [],
                'preferences': [f'promote stable pattern for {promo.get("template")}'],
            }
        })

    deduped = []
    seen = set()
    for row in candidates:
        key = (row.get('target_skill'), row.get('source_template'), row.get('source'))
        if key in seen:
            continue
        seen.add(key)
        deduped.append(row)

    out = data_dir / 'evolution-writeback-candidates.jsonl'
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as f:
        for row in deduped:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')

    by_source = Counter(row.get('source', 'unknown') for row in deduped)
    by_target_skill = Counter(row.get('target_skill', 'unknown') for row in deduped)
    stats = {
        'candidate_count': len(deduped),
        'raw_candidate_count': len(candidates),
        'deduped_count': len(candidates) - len(deduped),
        'template_count': len(templates),
        'by_source': dict(by_source),
        'by_target_skill': dict(by_target_skill),
        'output': str(out),
        'candidates': deduped,
    }
    return stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA), help='override data dir for testing or stress runs')
    args = parser.parse_args()
    print(json.dumps(prepare_candidates(Path(args.data_dir).resolve()), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
