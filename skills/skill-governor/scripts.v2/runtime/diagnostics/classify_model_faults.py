#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def classify(text: str):
    t = (text or '').lower()
    if 'insufficient_balance' in t or '余额不足' in t:
        return 'provider_balance_exhausted'
    if 'no available accounts' in t:
        return 'provider_capacity_exhausted'
    if '401' in t or 'unauthorized' in t or 'no api key found' in t:
        return 'provider_auth_failure'
    if '429' in t or 'rate limit' in t:
        return 'provider_rate_limit'
    if '503' in t or 'model_not_found' in t:
        return 'provider_model_unavailable'
    if 'fallback' in t and ('失效' in t or '连续失败' in t or '失败' in t):
        return 'fallback_chain_failure'
    if '旧配置' in t or 'stale session' in t or '陈旧' in t:
        return 'stale_session_or_config_drift'
    return 'unknown_model_chain_fault'


def main():
    ap = argparse.ArgumentParser(description='Classify model-chain failure samples for Governor.')
    ap.add_argument('--input', default='')
    ap.add_argument('--file', default='')
    args = ap.parse_args()

    samples = []
    if args.file:
        text = Path(args.file).read_text(encoding='utf-8')
        samples = [line for line in text.splitlines() if line.strip()]
    elif args.input:
        samples = [args.input]
    else:
        samples = [
            'INSUFFICIENT_BALANCE',
            'No available accounts: no available accounts',
            '401 Unauthorized',
            'fallback 链连续失效',
            '会话还在吃旧配置，stale session',
        ]

    result = []
    for s in samples:
        result.append({'sample': s, 'fault_class': classify(s)})

    print(json.dumps({'count': len(result), 'results': result}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
