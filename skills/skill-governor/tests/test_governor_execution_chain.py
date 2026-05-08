#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    with tempfile.TemporaryDirectory() as td:
        data_dir = Path(td)

        # high-yield path should choose compressed_context and persist bridge info into ledger
        high = run_json([
            'python3', str(SCRIPTS / 'governor_execution_chain.py'),
            '--task', '帮我做 GitHub 源码深度分析并交付飞书文档',
            '--command', 'find skills -maxdepth 3 -type f | sort',
            '--cwd', str(ROOT.parents[1]),
            '--data-dir', str(data_dir),
            '--success'
        ])
        assert high['context_mode'] == 'compressed_context', high
        assert high['final_context'], high
        assert high['downstream_packet']['context_mode'] == 'compressed_context', high
        assert high['downstream_packet']['selected_context'] == high['final_context'], high
        assert high['ledger_row']['bridge_decision'] == 'compressed_context', high
        assert high['ledger_row']['bridge_savings_rate_est'] > 0.15, high

        # low-yield path should stay raw_context and still deliver raw text downstream
        low = run_json([
            'python3', str(SCRIPTS / 'governor_execution_chain.py'),
            '--task', '帮我看下 git status 就行',
            '--command', 'git status --short',
            '--cwd', str(ROOT.parents[1]),
            '--data-dir', str(data_dir),
            '--success'
        ])
        assert low['context_mode'] == 'raw_context', low
        assert low['final_context'] is not None, low
        assert low['downstream_packet']['context_mode'] == 'raw_context', low
        assert low['downstream_packet']['selected_context'] == low['final_context'], low
        assert low['ledger_row']['bridge_decision'] == 'raw_context', low

        ledger = data_dir / 'execution-ledger.jsonl'
        rows = [json.loads(line) for line in ledger.read_text(encoding='utf-8').splitlines() if line.strip()]
        assert len(rows) == 2, rows

    print(json.dumps({'ok': True, 'high': high, 'low': low}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
