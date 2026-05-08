#!/usr/bin/env python3
import argparse
import json
import os
import sys
from typing import Any, Dict, List

import requests


def _read_text(path: str) -> str:
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def polish_text(text: str, title: str | None = None, glossary: List[str] | None = None) -> Dict[str, Any]:
    base_url = os.environ.get('BASE_URL') or os.environ.get('OPENAI_BASE_URL')
    api_key = os.environ.get('API_KEY') or os.environ.get('OPENAI_API_KEY')
    model = os.environ.get('MODEL_ID') or os.environ.get('OPENAI_MODEL')
    if not base_url or not api_key or not model:
        raise RuntimeError('Missing BASE_URL/API_KEY/MODEL_ID (or OPENAI_* equivalents) for transcript polishing')

    glossary_text = '\n'.join(f'- {item}' for item in (glossary or [])) or '（无）'
    system_prompt = (
        '你是一个ASR文字稿纠错助手。你的任务不是总结，而是把语音转写的原稿校正成更自然、可读的中文文本。'
        '请严格遵守：\n'
        '1) 尽量保留原意，不要编造未出现的信息；\n'
        '2) 允许修正明显同音字、错别字、断句、标点；\n'
        '3) 若专有名词或术语高概率可判断，可直接修正；若优先词表中存在高概率对应项，优先使用词表原词；\n'
        '4) 对无法确定的地方，宁可保守，不要过度脑补；\n'
        '5) 若一句话中只有局部词错，不要整句重写；优先做局部替换；\n'
        '6) 输出 JSON，字段为 polished_text, change_notes。'
    )
    user_prompt = (
        f'标题：{title or "未提供"}\n\n'
        f'优先词表/术语：\n{glossary_text}\n\n'
        '下面是原始 ASR 文本，请仅做纠错与润色，不要摘要：\n\n'
        f'{text[:120000]}'
    )
    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ],
        'temperature': 0.1,
        'response_format': {'type': 'json_object'},
    }
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    resp = requests.post(base_url.rstrip('/') + '/chat/completions', headers=headers, json=payload, timeout=240)
    resp.raise_for_status()
    data = resp.json()
    content = data['choices'][0]['message']['content']
    parsed = json.loads(content)
    return {
        'model': model,
        'polished_text': parsed.get('polished_text', ''),
        'change_notes': parsed.get('change_notes', []),
        'raw': data,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Polish ASR transcript text for bdpan-video-summary')
    parser.add_argument('--transcript-file', required=True)
    parser.add_argument('--title')
    parser.add_argument('--glossary', action='append', default=[])
    args = parser.parse_args()

    try:
        text = _read_text(args.transcript_file)
        result = polish_text(text, title=args.title, glossary=args.glossary)
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 0
    except Exception as exc:
        json.dump({'ok': False, 'error': str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
