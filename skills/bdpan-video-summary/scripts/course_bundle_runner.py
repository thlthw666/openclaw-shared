#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from delivery_template import DEFAULT_CHUNK_SIZE, build_course_bundle_delivery
from resolve_source import probe_share
from run_pipeline import run_pipeline


RUNNER_VERSION = 'bdpan-course-bundle-runner-v1'
ROOT = Path(__file__).resolve().parents[1]
PROGRESS_RUNNER = Path(__file__).resolve().parents[2] / 'orchestration-frontdoor' / 'scripts' / 'subagent_progress_runner.py'


class BundleRunnerError(Exception):
    pass


def safe_name(text: str) -> str:
    value = (text or 'item').strip()
    value = value.replace('/', '__').replace('\\', '__')
    value = re.sub(r'\s+', '-', value)
    value = re.sub(r'[^0-9A-Za-z\u4e00-\u9fff._-]+', '-', value)
    value = re.sub(r'-{2,}', '-', value)
    value = value.strip('-._')
    return value or 'item'


def write_json(path: Path, payload: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def load_result_json(path_str: str) -> Dict[str, Any]:
    data = json.loads(Path(path_str).read_text(encoding='utf-8'))
    if isinstance(data, dict) and data.get('ok') is True:
        return data
    if isinstance(data, dict) and {'source', 'transcript_raw'} <= set(data.keys()):
        return {'ok': True, **data}
    raise BundleRunnerError(f'invalid lesson result json: {path_str}')


def unwrap_result(data: Dict[str, Any]) -> Dict[str, Any]:
    if data.get('ok') is True:
        return {k: v for k, v in data.items() if k not in {'ok', 'error'}}
    return data


def sort_video_candidates(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(items, key=lambda item: (item.get('path') or item.get('name') or ''))


def select_share_candidates(
    source_meta: Dict[str, Any],
    selected_share_paths: List[str],
    selected_fs_ids: List[str],
) -> List[Dict[str, Any]]:
    candidates = sort_video_candidates(source_meta.get('video_candidates') or [])
    if not selected_share_paths and not selected_fs_ids:
        return candidates

    selected: List[Dict[str, Any]] = []
    seen = set()
    by_path = {item.get('path'): item for item in candidates}
    by_fs_id = {str(item.get('fs_id')): item for item in candidates}

    for share_path in selected_share_paths:
        item = by_path.get(share_path)
        if item is None:
            raise BundleRunnerError(f'no share video candidate matched path={share_path}')
        key = item.get('path') or str(item.get('fs_id'))
        if key not in seen:
            selected.append(item)
            seen.add(key)

    for fs_id in selected_fs_ids:
        item = by_fs_id.get(str(fs_id))
        if item is None:
            raise BundleRunnerError(f'no share video candidate matched fs_id={fs_id}')
        key = item.get('path') or str(item.get('fs_id'))
        if key not in seen:
            selected.append(item)
            seen.add(key)

    return sort_video_candidates(selected)


def emit_progress(
    launcher_state: str | None,
    progress_state: str | None,
    session_state: str | None,
    milestone: str,
    status: str,
    note: str,
):
    if not launcher_state:
        return None
    cmd = [
        sys.executable,
        str(PROGRESS_RUNNER),
        '--launcher-state',
        str(Path(launcher_state).resolve()),
        '--milestone',
        milestone,
        '--status',
        status,
        '--note',
        note,
        '--write',
    ]
    if progress_state:
        cmd.extend(['--progress-state', str(Path(progress_state).resolve())])
    if session_state:
        cmd.extend(['--session-state', str(Path(session_state).resolve())])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise BundleRunnerError(
            f'progress runner failed ({proc.returncode}): {proc.stdout}\n{proc.stderr}'.strip()
        )
    return json.loads(proc.stdout)


def default_output_dir(bundle_title: str) -> Path:
    return Path(tempfile.gettempdir()) / 'bdpan-course-bundles' / safe_name(bundle_title)


def copy_result_into_standard_path(result: Dict[str, Any], target_path: Path):
    target_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(target_path, {'ok': True, **result})


def read_existing_result(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists() or path.stat().st_size == 0:
        return None
    data = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(data, dict) and data.get('ok') is True:
        return unwrap_result(data)
    if isinstance(data, dict) and {'source', 'transcript_raw'} <= set(data.keys()):
        return data
    return None


def run_share_bundle(args: argparse.Namespace, output_dir: Path) -> Dict[str, Any]:
    source_meta = probe_share(args.share_url, args.pwd, recursive=True)
    source_meta_path = output_dir / 'source_meta.json'
    write_json(source_meta_path, source_meta)

    selected = select_share_candidates(
        source_meta,
        selected_share_paths=args.selected_share_path or [],
        selected_fs_ids=args.selected_fs_id or [],
    )
    if not selected:
        raise BundleRunnerError('no video candidates selected for bundle run')

    emit_progress(
        args.launcher_state,
        args.progress_state,
        args.session_state,
        'P4：标准 runner 已解析课程目录',
        'in_progress',
        f'已解析 {len(selected)} 个视频候选，输出目录={output_dir}',
    )

    results_dir = output_dir / 'results'
    results_dir.mkdir(parents=True, exist_ok=True)
    lesson_results: List[Dict[str, Any]] = []
    result_paths: List[str] = []
    reused_count = 0
    processed_count = 0

    for idx, item in enumerate(selected, start=1):
        lesson_name = item.get('name') or item.get('path') or f'lesson-{idx}'
        result_path = results_dir / f'{idx:02d}-{safe_name(lesson_name)}.json'
        existing = None if args.force_rerun else read_existing_result(result_path)
        if existing is not None:
            result = existing
            reused_count += 1
            action_word = '复用'
        else:
            payload = run_pipeline(
                share_url=args.share_url,
                pwd=args.pwd,
                selected_share_path=item.get('path'),
                selected_fs_id=item.get('fs_id'),
                language=args.language,
                quality_preset=args.quality_preset,
                model=args.model,
                compute_type=args.compute_type,
                beam_size=args.beam_size,
                stream_type=args.stream_type,
                max_segments=args.max_segments,
                skip_polish=args.skip_polish,
                skip_summary=args.skip_summary,
                glossary=args.glossary,
                chunk_size=args.chunk_size,
                delivery_style=args.delivery_style,
                include_raw_transcript=args.include_raw_transcript,
                keep_temp=args.keep_temp,
            )
            if not payload.get('ok'):
                raise BundleRunnerError(f'lesson pipeline failed for {lesson_name}: {payload.get("error")}')
            result = unwrap_result(payload)
            copy_result_into_standard_path(result, result_path)
            processed_count += 1
            action_word = '完成'

        lesson_results.append(result)
        result_paths.append(str(result_path))
        emit_progress(
            args.launcher_state,
            args.progress_state,
            args.session_state,
            f'P4：标准 runner 已{action_word}单课 {idx}/{len(selected)}',
            'in_progress',
            f'{lesson_name} -> {result_path}',
        )

    bundle_summary_markdown = ''
    if args.bundle_summary_file:
        bundle_summary_markdown = Path(args.bundle_summary_file).read_text(encoding='utf-8')

    bundle_delivery = build_course_bundle_delivery(
        args.bundle_title,
        lesson_results,
        chunk_size=args.chunk_size,
        delivery_style=args.delivery_style,
        include_raw_transcript=args.include_raw_transcript,
        bundle_summary_markdown=bundle_summary_markdown,
        gap_notes=args.gap_note or [],
    )
    bundle_markdown_path = output_dir / 'bundle_delivery.md'
    bundle_markdown_path.write_text(bundle_delivery['markdown'], encoding='utf-8')
    bundle_delivery_path = output_dir / 'bundle_delivery.json'
    write_json(bundle_delivery_path, {'ok': True, 'bundle_title': args.bundle_title, 'delivery': bundle_delivery})

    manifest = {
        'runner_version': RUNNER_VERSION,
        'mode': 'share_link',
        'bundle_title': args.bundle_title,
        'share_url': args.share_url,
        'selected_count': len(selected),
        'selected_entries': [
            {
                'name': item.get('name'),
                'path': item.get('path'),
                'fs_id': item.get('fs_id'),
                'size': item.get('size'),
            }
            for item in selected
        ],
        'result_paths': result_paths,
        'source_meta_path': str(source_meta_path),
        'bundle_delivery_path': str(bundle_delivery_path),
        'bundle_markdown_path': str(bundle_markdown_path),
        'processed_count': processed_count,
        'reused_count': reused_count,
    }
    write_json(output_dir / 'course_manifest.json', manifest)

    return {
        'mode': 'share_link',
        'source_meta_path': str(source_meta_path),
        'selected_entries': manifest['selected_entries'],
        'result_paths': result_paths,
        'processed_count': processed_count,
        'reused_count': reused_count,
        'bundle_delivery': bundle_delivery,
        'bundle_delivery_path': str(bundle_delivery_path),
        'bundle_markdown_path': str(bundle_markdown_path),
    }


def run_result_json_bundle(args: argparse.Namespace, output_dir: Path) -> Dict[str, Any]:
    results_dir = output_dir / 'results'
    results_dir.mkdir(parents=True, exist_ok=True)
    lesson_results: List[Dict[str, Any]] = []
    result_paths: List[str] = []

    emit_progress(
        args.launcher_state,
        args.progress_state,
        args.session_state,
        'P4：标准 runner 已装载既有单课结果',
        'in_progress',
        f'既有 result-json 数量={len(args.result_json or [])}，输出目录={output_dir}',
    )

    for idx, path_str in enumerate(args.result_json or [], start=1):
        payload = load_result_json(path_str)
        result = unwrap_result(payload)
        lesson_name = ((result.get('source') or {}).get('selected_name') or (result.get('source') or {}).get('title') or Path(path_str).stem)
        target_path = results_dir / f'{idx:02d}-{safe_name(lesson_name)}.json'
        copy_result_into_standard_path(result, target_path)
        lesson_results.append(result)
        result_paths.append(str(target_path))
        emit_progress(
            args.launcher_state,
            args.progress_state,
            args.session_state,
            f'P4：标准 runner 已归档单课 {idx}/{len(args.result_json or [])}',
            'in_progress',
            f'{lesson_name} -> {target_path}',
        )

    bundle_summary_markdown = ''
    if args.bundle_summary_file:
        bundle_summary_markdown = Path(args.bundle_summary_file).read_text(encoding='utf-8')

    bundle_delivery = build_course_bundle_delivery(
        args.bundle_title,
        lesson_results,
        chunk_size=args.chunk_size,
        delivery_style=args.delivery_style,
        include_raw_transcript=args.include_raw_transcript,
        bundle_summary_markdown=bundle_summary_markdown,
        gap_notes=args.gap_note or [],
    )
    bundle_markdown_path = output_dir / 'bundle_delivery.md'
    bundle_markdown_path.write_text(bundle_delivery['markdown'], encoding='utf-8')
    bundle_delivery_path = output_dir / 'bundle_delivery.json'
    write_json(bundle_delivery_path, {'ok': True, 'bundle_title': args.bundle_title, 'delivery': bundle_delivery})

    manifest = {
        'runner_version': RUNNER_VERSION,
        'mode': 'result_json',
        'bundle_title': args.bundle_title,
        'input_result_json': list(args.result_json or []),
        'result_paths': result_paths,
        'bundle_delivery_path': str(bundle_delivery_path),
        'bundle_markdown_path': str(bundle_markdown_path),
    }
    write_json(output_dir / 'course_manifest.json', manifest)

    return {
        'mode': 'result_json',
        'result_paths': result_paths,
        'processed_count': 0,
        'reused_count': len(result_paths),
        'bundle_delivery': bundle_delivery,
        'bundle_delivery_path': str(bundle_delivery_path),
        'bundle_markdown_path': str(bundle_markdown_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Standard runner for bdpan course-bundle long tasks')
    parser.add_argument('--bundle-title', required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--share-url')
    source.add_argument('--result-json', action='append')
    parser.add_argument('--pwd')
    parser.add_argument('--selected-share-path', action='append', default=[])
    parser.add_argument('--selected-fs-id', action='append', default=[])
    parser.add_argument('--bundle-summary-file')
    parser.add_argument('--gap-note', action='append', default=[])
    parser.add_argument('--output-dir')
    parser.add_argument('--force-rerun', action='store_true')

    parser.add_argument('--language', default='zh')
    parser.add_argument('--quality-preset', choices=['fast', 'balanced'], default='balanced')
    parser.add_argument('--model')
    parser.add_argument('--compute-type')
    parser.add_argument('--beam-size', type=int)
    parser.add_argument('--stream-type', default='M3U8_AUTO_480')
    parser.add_argument('--max-segments', type=int)
    parser.add_argument('--skip-polish', action='store_true')
    parser.add_argument('--skip-summary', action='store_true')
    parser.add_argument('--glossary', action='append', default=[])
    parser.add_argument('--chunk-size', type=int, default=DEFAULT_CHUNK_SIZE)
    parser.add_argument('--delivery-style', choices=['clean', 'audit'], default='clean')
    parser.add_argument('--include-raw-transcript', action='store_true')
    parser.add_argument('--keep-temp', action='store_true')

    parser.add_argument('--launcher-state')
    parser.add_argument('--progress-state')
    parser.add_argument('--session-state')
    args = parser.parse_args()

    output_dir = Path(args.output_dir).resolve() if args.output_dir else default_output_dir(args.bundle_title)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        if args.share_url:
            run_result = run_share_bundle(args, output_dir)
        else:
            run_result = run_result_json_bundle(args, output_dir)

        run_state = {
            'ok': True,
            'runner_version': RUNNER_VERSION,
            'bundle_title': args.bundle_title,
            'output_dir': str(output_dir),
            'mode': run_result['mode'],
            'result_paths': run_result['result_paths'],
            'result_count': len(run_result['result_paths']),
            'processed_count': run_result['processed_count'],
            'reused_count': run_result['reused_count'],
            'bundle_delivery_path': run_result['bundle_delivery_path'],
            'bundle_markdown_path': run_result['bundle_markdown_path'],
            'delivery': {
                'template_name': run_result['bundle_delivery']['template_name'],
                'doc_title': run_result['bundle_delivery']['doc_title'],
                'chunk_count': run_result['bundle_delivery']['chunk_count'],
                'lesson_count': run_result['bundle_delivery'].get('lesson_count'),
                'feishu_plan_step_count': run_result['bundle_delivery']['feishu_plan']['step_count'],
            },
        }
        if 'source_meta_path' in run_result:
            run_state['source_meta_path'] = run_result['source_meta_path']
            run_state['selected_entries'] = run_result.get('selected_entries', [])
        run_state_path = output_dir / 'run_state.json'
        write_json(run_state_path, run_state)

        emit_progress(
            args.launcher_state,
            args.progress_state,
            args.session_state,
            'P4：标准 runner 已完成 bundle 收口',
            'milestone_reached',
            f'bundle={args.bundle_title}，result_count={run_state["result_count"]}，output_dir={output_dir}',
        )

        print(json.dumps(run_state, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        error = {
            'ok': False,
            'runner_version': RUNNER_VERSION,
            'bundle_title': args.bundle_title,
            'output_dir': str(output_dir),
            'error': str(exc),
        }
        print(json.dumps(error, ensure_ascii=False, indent=2))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
