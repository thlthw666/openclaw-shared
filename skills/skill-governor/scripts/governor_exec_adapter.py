#!/usr/bin/env python3
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROXY = ROOT / 'scripts' / 'rtk_exec_proxy.py'


def run_proxy(command: str, cwd: str | None):
    out = subprocess.check_output(['python3', str(PROXY), '--command', command, '--cwd', cwd or '.'], text=True)
    return json.loads(out)


def should_proxy(result: dict) -> bool:
    # 最小门槛：命中规则，且估算节省 >= 0.15 才值得走压缩上下文
    return bool(result.get('rule')) and result.get('savings_rate_est', 0) >= 0.15


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--command', required=True)
    parser.add_argument('--cwd', default='.')
    args = parser.parse_args()

    result = run_proxy(args.command, args.cwd)
    payload = {
        'command': args.command,
        'cwd': args.cwd,
        'should_proxy': should_proxy(result),
        'mode': result.get('mode'),
        'rule': result.get('rule'),
        'raw_tokens_est': result.get('raw_tokens_est'),
        'compressed_tokens_est': result.get('compressed_tokens_est'),
        'savings_rate_est': result.get('savings_rate_est'),
        'recommended_context': result.get('compression_meta', {}).get('text') if should_proxy(result) else None,
        'note': 'Governor-facing exec adapter: decide whether this command should go through RTK-style compressed context.'
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
