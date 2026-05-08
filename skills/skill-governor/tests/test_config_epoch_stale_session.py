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
        shadow = run_json([
            'python3', str(SCRIPTS / 'shadow_mode.py'),
            '模型改了但会话可能还吃旧配置，继续排查',
            '--record',
            '--config-epoch', 'epoch-2026-04-20-1',
            '--data-dir', str(data_dir),
        ])
        assert shadow['config_epoch'] == 'epoch-2026-04-20-1', shadow

        chain = run_json([
            'python3', str(SCRIPTS / 'governor_execution_chain.py'),
            '--task', '模型改了但会话可能还吃旧配置，继续排查',
            '--command', 'git status --short',
            '--cwd', str(ROOT.parents[1]),
            '--data-dir', str(data_dir),
            '--config-epoch', 'epoch-2026-04-20-1',
            '--stale-session',
            '--success',
        ])
        row = chain['ledger_row']
        assert row['config_epoch'] == 'epoch-2026-04-20-1', row
        assert row['stale_session'] is True, row

        shim = run_json([
            'python3', str(SCRIPTS / 'governor_runtime_shim.py'),
            '--task', '模型改了但会话可能还吃旧配置，继续排查',
            '--command', 'git status --short',
            '--cwd', str(ROOT.parents[1]),
            '--data-dir', str(data_dir),
            '--config-epoch', 'epoch-2026-04-20-1',
            '--stale-session',
        ])
        packet = shim['packet']
        assert packet['config_epoch'] == 'epoch-2026-04-20-1', packet
        assert packet['stale_session'] is True, packet
        assert packet['ledger_fields']['config_epoch'] == 'epoch-2026-04-20-1', packet
        assert packet['ledger_fields']['stale_session'] is True, packet

        reflect = run_json(['python3', str(SCRIPTS / 'reflect_task.py'), '--data-dir', str(data_dir), '--trajectory-days', '1'])
        bucket = reflect['templates'][row['selected_template']]
        assert bucket['stale_session_runs'] >= 1, bucket
        assert bucket['config_epochs']['epoch-2026-04-20-1'] >= 1, bucket

    print(json.dumps({'ok': True, 'shadow': shadow, 'ledger_row': row, 'packet': packet, 'bucket': bucket}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
