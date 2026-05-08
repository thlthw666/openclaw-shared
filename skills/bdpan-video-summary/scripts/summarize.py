#!/usr/bin/env python3
import argparse
import json
import os
import sys
from typing import Any, Dict

import requests


def _read_text(path: str) -> str:
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def summarize_text(text: str, title: str | None = None) -> Dict[str, Any]:
    base_url = os.environ.get('BASE_URL') or os.environ.get('OPENAI_BASE_URL')
    api_key = os.environ.get('API_KEY') or os.environ.get('OPENAI_API_KEY')
    model = os.environ.get('MODEL_ID') or os.environ.get('OPENAI_MODEL')
    if not base_url or not api_key or not model:
        raise RuntimeError('Missing BASE_URL/API_KEY/MODEL_ID (or OPENAI_* equivalents) for summary generation')

    url = base_url.rstrip('/') + '/chat/completions'
    system_prompt = (
        '你是一个视频转文字与知识整理助手。给定视频文字稿，请输出：'
        '1) 5-8 句摘要；2) 结构化大纲；3) 关键观点；4) 如有行动建议则单列。'
        '要求中文输出，避免空话，保持信息密度高。'
    )
    user_prompt = (
        f'视频标题：{title or "未提供"}\n\n'
        '以下是视频文字稿，请整理成结构化总结。\n\n'
        f'{text[:120000]}'
    )
    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ],
        'temperature': 0.2,
    }
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=180)
    resp.raise_for_status()
    data = resp.json()
    content = data['choices'][0]['message']['content']
    return {
        'model': model,
        'summary_markdown': content,
        'raw': data,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Summarize transcript text for bdpan-video-summary MVP')
    parser.add_argument('--transcript-file', required=True)
    parser.add_argument('--title')
    args = parser.parse_args()

    try:
        text = _read_text(args.transcript_file)
        result = summarize_text(text, args.title)
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 0
    except Exception as exc:
        json.dump({'ok': False, 'error': str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
