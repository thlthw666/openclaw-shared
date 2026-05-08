#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

WORKDIR = '/root/.openclaw/workspace-tech-explorer-agent'
PROXY = Path(WORKDIR) / 'skills' / 'skill-governor' / 'scripts' / 'rtk_exec_proxy.py'

SAMPLES = [
    ('git status --short', WORKDIR),
    ('find skills -maxdepth 3 -type f | sort', WORKDIR),
    ('git diff --stat', WORKDIR),
]


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    results = []
    for command, cwd in SAMPLES:
        result = run_json(['python3', str(PROXY), '--command', command, '--cwd', cwd])
        results.append(result)
    avg = sum(r['savings_rate_est'] for r in results) / len(results)
    payload = {
        'sample_count': len(results),
        'average_savings_rate_est': round(avg, 4),
        'results': results,
        'note': 'Token savings are estimated from chars/token ≈ 4. Real tokenizer variance exists, but relative savings is directionally useful.'
    }
    out = Path(WORKDIR) / 'skills' / 'skill-governor' / 'data' / 'rtk-proxy-benchmark.json'
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
