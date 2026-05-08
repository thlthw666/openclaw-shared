#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

import requests


def tavily_search(query: str, search_depth: str = 'basic', max_results: int = 5) -> dict[str, Any]:
    api_key = os.getenv('TAVILY_API_KEY', '').strip()
    if not api_key:
        raise RuntimeError('TAVILY_API_KEY is not set')

    base_url = os.getenv('TAVILY_BASE_URL', 'https://api.tavily.com').rstrip('/')
    url = f"{base_url}/search"
    payload = {
        'api_key': api_key,
        'query': query,
        'search_depth': search_depth,
        'max_results': max_results,
        'include_answer': True,
    }
    resp = requests.post(url, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()


def main() -> int:
    parser = argparse.ArgumentParser(description='Run Tavily web search')
    parser.add_argument('query', nargs='+')
    parser.add_argument('--depth', default='basic', choices=['basic', 'advanced'])
    parser.add_argument('--max-results', type=int, default=5)
    args = parser.parse_args()

    try:
        result = tavily_search(' '.join(args.query), search_depth=args.depth, max_results=args.max_results)
    except Exception as e:
        print(f'ERROR: {e}', file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
