#!/usr/bin/env python3
import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional


QUALITY_PRESETS: Dict[str, Dict[str, Any]] = {
    'fast': {
        'model': 'tiny',
        'beam_size': 1,
        'compute_type': 'int8',
    },
    'balanced': {
        'model': 'small',
        'beam_size': 5,
        'compute_type': 'int8',
    },
}


def resolve_asr_settings(
    quality_preset: str = 'balanced',
    model_name: Optional[str] = None,
    beam_size: Optional[int] = None,
    compute_type: Optional[str] = None,
) -> Dict[str, Any]:
    preset = QUALITY_PRESETS.get(quality_preset)
    if not preset:
        raise ValueError(f'Unsupported quality preset: {quality_preset}')
    return {
        'quality_preset': quality_preset,
        'model_name': model_name or str(preset['model']),
        'beam_size': int(beam_size if beam_size is not None else preset['beam_size']),
        'compute_type': compute_type or str(preset['compute_type']),
    }


def load_model(
    model_name: str = "small",
    device: str = "cpu",
    compute_type: str = "int8",
):
    os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
    try:
        from faster_whisper import WhisperModel
    except Exception as exc:
        raise RuntimeError(
            'faster-whisper is not available in the current environment. '
            'Install it into the skill venv before running transcription.'
        ) from exc
    model = WhisperModel(model_name, device=device, compute_type=compute_type)
    setattr(model, '_bdpan_model_name', model_name)
    return model


def transcribe_with_model(
    model: Any,
    file_path: str,
    language: str = 'zh',
    beam_size: int = 5,
) -> Dict[str, Any]:
    segments, info = model.transcribe(
        file_path,
        language=language,
        beam_size=beam_size,
        vad_filter=True,
    )

    items: List[Dict[str, Any]] = []
    texts: List[str] = []
    for seg in segments:
        item = {
            'start': float(seg.start),
            'end': float(seg.end),
            'text': seg.text.strip(),
        }
        items.append(item)
        if item['text']:
            texts.append(item['text'])

    return {
        'backend': 'faster-whisper',
        'model': getattr(model, '_bdpan_model_name', None),
        'language': getattr(info, 'language', language),
        'language_probability': getattr(info, 'language_probability', None),
        'duration': getattr(info, 'duration', None),
        'duration_after_vad': getattr(info, 'duration_after_vad', None),
        'segments': items,
        'text': '\n'.join(texts),
    }


def transcribe_file(
    file_path: str,
    model_name: str = 'small',
    language: str = 'zh',
    device: str = 'cpu',
    compute_type: str = 'int8',
    beam_size: int = 5,
    quality_preset: Optional[str] = None,
) -> Dict[str, Any]:
    model = load_model(model_name=model_name, device=device, compute_type=compute_type)
    result = transcribe_with_model(model, file_path=file_path, language=language, beam_size=beam_size)
    if quality_preset:
        result['quality_preset'] = quality_preset
        result['beam_size'] = beam_size
        result['compute_type'] = compute_type
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description='Transcribe a local media file for bdpan-video-summary MVP')
    parser.add_argument('file_path')
    parser.add_argument('--quality-preset', choices=['fast', 'balanced'], default='balanced')
    parser.add_argument('--model')
    parser.add_argument('--language', default='zh')
    parser.add_argument('--device', default='cpu')
    parser.add_argument('--compute-type')
    parser.add_argument('--beam-size', type=int)
    args = parser.parse_args()

    try:
        asr = resolve_asr_settings(
            quality_preset=args.quality_preset,
            model_name=args.model,
            beam_size=args.beam_size,
            compute_type=args.compute_type,
        )
        result = transcribe_file(
            args.file_path,
            model_name=asr['model_name'],
            language=args.language,
            device=args.device,
            compute_type=asr['compute_type'],
            beam_size=asr['beam_size'],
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
