#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from governor_exec_adapter import run_proxy, should_proxy


def build_bridge_payload(command: str, cwd: str | None = None) -> dict:
    result = run_proxy(command, cwd)
    use_proxy = should_proxy(result)
    compression_meta = result.get('compression_meta') or {}
    return {
        'command': command,
        'cwd': cwd or '.',
        'bridge_decision': 'compressed_context' if use_proxy else 'raw_context',
        'should_proxy': use_proxy,
        'mode': result.get('mode'),
        'rule': result.get('rule'),
        'raw_tokens_est': result.get('raw_tokens_est'),
        'compressed_tokens_est': result.get('compressed_tokens_est'),
        'savings_rate_est': result.get('savings_rate_est'),
        'selected_context': compression_meta.get('text') if use_proxy else None,
        'compression_meta': compression_meta,
        'note': 'Governor pre-exec bridge: choose compressed or raw context before downstream execution chain consumes output.'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--command', required=True)
    parser.add_argument('--cwd', default='.')
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()

    payload = build_bridge_payload(args.command, args.cwd)
    if args.write_out:
        Path(args.write_out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
