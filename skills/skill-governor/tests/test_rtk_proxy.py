#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

WORKDIR = '/root/.openclaw/workspace-tech-explorer-agent'
PROXY = Path(WORKDIR) / 'skills' / 'skill-governor' / 'scripts' / 'rtk_exec_proxy.py'
BENCH = Path(WORKDIR) / 'skills' / 'skill-governor' / 'scripts' / 'benchmark_rtk_proxy.py'
DISCOVER = Path(WORKDIR) / 'skills' / 'skill-governor' / 'scripts' / 'rtk_discover.py'
ADAPTER = Path(WORKDIR) / 'skills' / 'skill-governor' / 'scripts' / 'governor_exec_adapter.py'


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    sample = run_json(['python3', str(PROXY), '--command', 'find skills -maxdepth 3 -type f | sort', '--cwd', WORKDIR])
    assert sample['raw_tokens_est'] >= sample['compressed_tokens_est'], sample
    assert sample['savings_rate_est'] > 0, sample
    assert sample['rule']['mode'] == 'find', sample

    bench = run_json(['python3', str(BENCH)])
    assert bench['sample_count'] == 3, bench
    assert bench['average_savings_rate_est'] > 0, bench

    discover = run_json(['python3', str(DISCOVER)])
    assert discover['covered_count'] >= 1, discover

    adapter = run_json(['python3', str(ADAPTER), '--command', 'find skills -maxdepth 3 -type f | sort', '--cwd', WORKDIR])
    assert adapter['should_proxy'] is True, adapter
    assert adapter['recommended_context'], adapter

    print(json.dumps({'ok': True, 'sample': sample, 'benchmark': bench, 'discover': discover, 'adapter': adapter}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
