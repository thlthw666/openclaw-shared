#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from delivery_template import DEFAULT_CHUNK_SIZE, build_course_bundle_delivery


def load_json(path_str: str) -> Dict[str, Any]:
    data = json.loads(Path(path_str).read_text(encoding='utf-8'))
    if isinstance(data, dict) and data.get('ok') is True:
        return data
    if isinstance(data, dict) and {'source', 'transcript_raw'} <= set(data.keys()):
        return data
    raise ValueError(f'invalid lesson result json: {path_str}')


def unwrap_result(data: Dict[str, Any]) -> Dict[str, Any]:
    if data.get('ok') is True:
        return {k: v for k, v in data.items() if k not in {'ok', 'error'}}
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description='Render a stable course-bundle delivery markdown for bdpan-video-summary long tasks')
    parser.add_argument('--bundle-title', required=True, help='Human-readable bundle title, e.g. 6-9课')
    parser.add_argument('--result-json', action='append', required=True, help='Lesson result JSON from run_pipeline.py (repeatable)')
    parser.add_argument('--bundle-summary-file', help='Optional markdown file for cross-lesson synthesis')
    parser.add_argument('--gap-note', action='append', default=[], help='Optional gap/risk note (repeatable)')
    parser.add_argument('--delivery-style', choices=['clean', 'audit'], default='clean')
    parser.add_argument('--include-raw-transcript', action='store_true')
    parser.add_argument('--chunk-size', type=int, default=DEFAULT_CHUNK_SIZE)
    args = parser.parse_args()

    bundle_summary_markdown = ''
    if args.bundle_summary_file:
        bundle_summary_markdown = Path(args.bundle_summary_file).read_text(encoding='utf-8')

    lesson_results: List[Dict[str, Any]] = [unwrap_result(load_json(path)) for path in args.result_json]
    delivery = build_course_bundle_delivery(
        args.bundle_title,
        lesson_results,
        chunk_size=args.chunk_size,
        delivery_style=args.delivery_style,
        include_raw_transcript=args.include_raw_transcript,
        bundle_summary_markdown=bundle_summary_markdown,
        gap_notes=args.gap_note,
    )

    payload = {
        'ok': True,
        'bundle_title': args.bundle_title,
        'lesson_count': len(lesson_results),
        'delivery': delivery,
    }
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write('\n')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        json.dump({'ok': False, 'error': str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        raise SystemExit(1)
