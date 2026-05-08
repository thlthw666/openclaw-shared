#!/usr/bin/env python3
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from delivery_template import DEFAULT_CHUNK_SIZE, build_single_video_delivery
from polish_transcript import polish_text
from summarize import summarize_text
from transcribe import resolve_asr_settings, transcribe_file
from transcribe_share_segments import transcribe_share_video


class PipelineError(Exception):
    pass


DEFAULT_GLOSSARY = [
    '外挂大脑',
    '训练营',
    '基因测序',
    '信息流',
    '全局视角',
    '按部就班',
    '数字化',
    '互联网',
    '线上世界',
    'CEO',
    'ATCG',
]


def stage_remote_path(remote_path: str, temp_root: str) -> Path:
    import os
    import subprocess

    env = os.environ.copy()
    env['PATH'] = f"{os.path.expanduser('~/.local/bin')}:{env.get('PATH', '')}"
    remote_name = Path(remote_path).name
    looks_like_file = bool(Path(remote_name).suffix)
    local_target = Path(temp_root) / remote_name if looks_like_file else Path(temp_root)
    proc = subprocess.run(['bdpan', 'download', remote_path, str(local_target)], capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise PipelineError(proc.stderr.strip() or proc.stdout.strip() or 'bdpan download failed')
    if local_target.is_file():
        return local_target
    candidates = list(Path(temp_root).rglob('*'))
    files = [p for p in candidates if p.is_file()]
    if not files:
        raise PipelineError('No downloaded media file found in temp directory')
    files.sort(key=lambda p: len(str(p)))
    return files[0]


def maybe_polish_text(
    text: str,
    title: Optional[str],
    language: str,
    enable: bool,
    glossary: Optional[List[str]] = None,
) -> Optional[Dict[str, Any]]:
    if not enable:
        return None
    if not text.strip():
        return None
    if language.lower() != 'zh':
        return None
    glossary = glossary or DEFAULT_GLOSSARY
    return polish_text(text=text, title=title, glossary=glossary)


def maybe_summarize_text(text: str, title: Optional[str], enable: bool) -> Optional[Dict[str, Any]]:
    if not enable:
        return None
    if not text.strip():
        return None
    return summarize_text(text=text, title=title)


def attach_delivery_payload(
    result: Dict[str, Any],
    chunk_size: int,
    include_raw_transcript: bool = False,
    delivery_style: str = 'clean',
) -> Dict[str, Any]:
    result['delivery'] = build_single_video_delivery(
        result,
        chunk_size=chunk_size,
        include_raw_transcript=include_raw_transcript,
        delivery_style=delivery_style,
    )
    return result


def run_remote_pipeline(args: argparse.Namespace, temp_root: str, asr: Dict[str, Any]) -> Dict[str, Any]:
    staged = stage_remote_path(args.remote_path, temp_root)
    transcript = transcribe_file(
        str(staged),
        model_name=asr['model_name'],
        language=args.language,
        device='cpu',
        compute_type=asr['compute_type'],
        beam_size=asr['beam_size'],
        quality_preset=asr['quality_preset'],
    )
    raw_text = transcript.get('text', '')
    title = Path(args.remote_path).name
    polished = maybe_polish_text(
        text=raw_text,
        title=title,
        language=args.language,
        enable=not args.skip_polish,
        glossary=args.glossary,
    )
    summary = maybe_summarize_text(
        text=(polished or {}).get('polished_text') or raw_text,
        title=title,
        enable=not args.skip_summary,
    )
    return {
        'source': {
            'source_type': 'remote_path',
            'remote_path': args.remote_path,
            'title': title,
        },
        'staging': {
            'staging_mode': 'remote-download-temp',
            'local_temp_file': str(staged),
        },
        'transcript_raw': transcript,
        'transcript_polished': polished,
        'summary': summary,
        'asr': asr,
    }


def run_share_direct_pipeline(args: argparse.Namespace, asr: Dict[str, Any]) -> Dict[str, Any]:
    result = transcribe_share_video(
        share_url=args.share_url,
        pwd=args.pwd,
        selected_share_path=args.selected_share_path,
        selected_fs_id=args.selected_fs_id,
        stream_type=args.stream_type,
        model_name=asr['model_name'],
        language=args.language,
        compute_type=asr['compute_type'],
        beam_size=asr['beam_size'],
        max_segments=args.max_segments,
        quality_preset=asr['quality_preset'],
    )
    raw_text = result['transcript'].get('text', '')
    title = result['source'].get('selected_name')
    polished = maybe_polish_text(
        text=raw_text,
        title=title,
        language=args.language,
        enable=not args.skip_polish,
        glossary=args.glossary,
    )
    summary = maybe_summarize_text(
        text=(polished or {}).get('polished_text') or raw_text,
        title=title,
        enable=not args.skip_summary,
    )
    return {
        'source': result['source'],
        'staging': {
            'staging_mode': 'share-direct-streaming',
            'persistent_local_video_copy': False,
        },
        'transcript_raw': result['transcript'],
        'transcript_polished': polished,
        'summary': summary,
        'processed_segments': result.get('processed_segments', []),
        'asr': asr,
    }


def build_pipeline_args(
    *,
    remote_path: str | None,
    share_url: str | None,
    pwd: str | None,
    selected_share_path: str | None,
    selected_fs_id: str | None,
    language: str,
    stream_type: str,
    max_segments: int | None,
    skip_polish: bool,
    skip_summary: bool,
    glossary: Optional[List[str]],
) -> argparse.Namespace:
    return argparse.Namespace(
        remote_path=remote_path,
        share_url=share_url,
        pwd=pwd,
        selected_share_path=selected_share_path,
        selected_fs_id=selected_fs_id,
        language=language,
        stream_type=stream_type,
        max_segments=max_segments,
        skip_polish=skip_polish,
        skip_summary=skip_summary,
        glossary=list(glossary or []),
    )


def run_pipeline(
    *,
    remote_path: str | None = None,
    share_url: str | None = None,
    pwd: str | None = None,
    selected_share_path: str | None = None,
    selected_fs_id: str | None = None,
    language: str = 'zh',
    quality_preset: str = 'balanced',
    model: str | None = None,
    compute_type: str | None = None,
    beam_size: int | None = None,
    stream_type: str = 'M3U8_AUTO_480',
    max_segments: int | None = None,
    skip_polish: bool = False,
    skip_summary: bool = False,
    glossary: Optional[List[str]] = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    delivery_style: str = 'clean',
    include_raw_transcript: bool = False,
    keep_temp: bool = False,
) -> Dict[str, Any]:
    if bool(remote_path) == bool(share_url):
        raise ValueError('exactly one of remote_path/share_url is required')

    temp_root = tempfile.mkdtemp(prefix='bdpan-video-summary-')
    try:
        asr = resolve_asr_settings(
            quality_preset=quality_preset,
            model_name=model,
            beam_size=beam_size,
            compute_type=compute_type,
        )
        pipeline_args = build_pipeline_args(
            remote_path=remote_path,
            share_url=share_url,
            pwd=pwd,
            selected_share_path=selected_share_path,
            selected_fs_id=selected_fs_id,
            language=language,
            stream_type=stream_type,
            max_segments=max_segments,
            skip_polish=skip_polish,
            skip_summary=skip_summary,
            glossary=glossary,
        )

        if remote_path:
            result = run_remote_pipeline(pipeline_args, temp_root, asr)
        else:
            result = run_share_direct_pipeline(pipeline_args, asr)

        result = attach_delivery_payload(
            result,
            chunk_size=chunk_size,
            include_raw_transcript=include_raw_transcript,
            delivery_style=delivery_style,
        )
        payload: Dict[str, Any] = {
            'ok': True,
            **result,
        }
        if keep_temp:
            payload['runtime'] = {
                'temp_root': temp_root,
                'temp_root_retained': True,
            }
        return payload
    except Exception as exc:
        payload = {'ok': False, 'error': str(exc)}
        if keep_temp:
            payload['runtime'] = {
                'temp_root': temp_root,
                'temp_root_retained': True,
            }
        return payload
    finally:
        if not keep_temp:
            shutil.rmtree(temp_root, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description='Run bdpan-video-summary pipeline')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--remote-path')
    group.add_argument('--share-url')
    parser.add_argument('--pwd')
    parser.add_argument('--selected-share-path', help='Full share path from resolve_source.py for the chosen video')
    parser.add_argument('--selected-fs-id')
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
    args = parser.parse_args()

    payload = run_pipeline(
        remote_path=args.remote_path,
        share_url=args.share_url,
        pwd=args.pwd,
        selected_share_path=args.selected_share_path,
        selected_fs_id=args.selected_fs_id,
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

    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write('\n')
    if args.keep_temp and payload.get('runtime', {}).get('temp_root'):
        print(f"[keep-temp] {payload['runtime']['temp_root']}", file=sys.stderr)
    return 0 if payload.get('ok') else 1


if __name__ == '__main__':
    raise SystemExit(main())
