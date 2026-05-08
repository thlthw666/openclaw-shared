#!/usr/bin/env python3
import argparse
import json
import sys
from typing import Any, Dict, List

from share_direct import resolve_share_direct
from transcribe import load_model, resolve_asr_settings, transcribe_with_model


class SegmentTranscribeError(Exception):
    pass


def transcribe_share_video(
    share_url: str,
    pwd: str | None,
    selected_share_path: str | None,
    selected_fs_id: str | None,
    stream_type: str,
    model_name: str,
    language: str,
    compute_type: str,
    beam_size: int,
    max_segments: int | None = None,
    quality_preset: str | None = None,
) -> Dict[str, Any]:
    source = resolve_share_direct(
        share_url=share_url,
        pwd=pwd,
        selected_share_path=selected_share_path,
        selected_fs_id=selected_fs_id,
        stream_type=stream_type,
    )
    segments = source.get('segments') or []
    if not segments:
        raise SegmentTranscribeError('No stream segments were resolved from share_direct')
    if max_segments is not None:
        segments = segments[:max_segments]

    model = load_model(model_name=model_name, device='cpu', compute_type=compute_type)
    merged_segments: List[Dict[str, Any]] = []
    merged_texts: List[str] = []
    offset = 0.0
    processed_segments: List[Dict[str, Any]] = []

    for idx, seg in enumerate(segments, start=1):
        url = seg['url']
        duration = float(seg.get('duration') or 0.0)
        result = transcribe_with_model(model, url, language=language, beam_size=beam_size)
        for item in result['segments']:
            merged = {
                'source_segment_index': idx,
                'start': round(offset + float(item['start']), 3),
                'end': round(offset + float(item['end']), 3),
                'text': item['text'],
            }
            merged_segments.append(merged)
            if item['text']:
                merged_texts.append(item['text'])
        processed_segments.append({
            'index': idx,
            'duration_hint': duration,
            'url': url,
            'transcript_text': result['text'],
            'language': result.get('language'),
        })
        offset += duration if duration > 0 else float(result.get('duration') or 0.0)

    return {
        'ok': True,
        'source': {
            'source_type': 'share_link',
            'share_url': share_url,
            'selected_path': source.get('selected_path'),
            'selected_name': source.get('selected_name'),
            'selected_fs_id': source.get('selected_fs_id'),
            'stream_type': source.get('stream_type'),
            'streaming_url': source.get('streaming_url'),
            'segment_count': len(segments),
        },
        'transcript': {
            'backend': 'faster-whisper',
            'model': model_name,
            'language': language,
            'beam_size': beam_size,
            'compute_type': compute_type,
            'quality_preset': quality_preset,
            'segments': merged_segments,
            'text': '\n'.join(merged_texts),
        },
        'processed_segments': processed_segments,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Transcribe a Baidu share video by streaming ts segments one by one')
    parser.add_argument('--share-url', required=True)
    parser.add_argument('--pwd')
    parser.add_argument('--selected-share-path')
    parser.add_argument('--selected-fs-id')
    parser.add_argument('--stream-type', default='M3U8_AUTO_480')
    parser.add_argument('--quality-preset', choices=['fast', 'balanced'], default='balanced')
    parser.add_argument('--model')
    parser.add_argument('--language', default='zh')
    parser.add_argument('--compute-type')
    parser.add_argument('--beam-size', type=int)
    parser.add_argument('--max-segments', type=int)
    args = parser.parse_args()

    try:
        asr = resolve_asr_settings(
            quality_preset=args.quality_preset,
            model_name=args.model,
            beam_size=args.beam_size,
            compute_type=args.compute_type,
        )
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
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 0
    except Exception as exc:
        json.dump({'ok': False, 'error': str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
