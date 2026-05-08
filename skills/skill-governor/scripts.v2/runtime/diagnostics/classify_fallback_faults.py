#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def classify(text: str):
    t = (text or '').lower()
    if 'fallback' in t and ('连续失效' in t or '继续吃旧' in t or '旧 fallback' in t or 'fallback 链' in t):
        return 'fallback_chain_failure'
    if '旧 session' in t or '旧配置' in t or 'stale session' in t:
        return 'stale_session_fallback_drift'
    if 'model_not_found' in t or '503' in t:
        return 'provider_model_unavailable'
    if 'rate limit' in t or '429' in t:
        return 'provider_rate_limit'
    return 'unknown_fallback_fault'


def main():
    ap = argparse.ArgumentParser(description='Classify fallback routing faults for Governor.')
    ap.add_argument('--input', default='')
    args = ap.parse_args()
    samples = [args.input] if args.input else [
        'fallback 链连续失效',
        '旧 session 继续吃旧 fallback',
        'HTTP 503 model_not_found',
        'rate limit then fallback failed',
    ]
    out = [{'sample': s, 'fault_class': classify(s)} for s in samples]
    print(json.dumps({'count': len(out), 'results': out}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
