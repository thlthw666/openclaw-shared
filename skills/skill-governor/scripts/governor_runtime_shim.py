#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from governor_execution_chain import run_chain

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'


def build_runtime_shim_packet(task: str, command: str, cwd: str | None, data_dir: Path, config_epoch: str = 'epoch-unknown', stale_session: bool = False):
    chain = run_chain(task, command, cwd, data_dir, success=True, config_epoch=config_epoch, stale_session=stale_session)
    packet = {
        'runtime_hook_version': 'rtk-governor-shim-v2',
        'task_text': chain['task_text'],
        'template': (chain.get('route') or {}).get('template') or 'autonomous_task',
        'bridge_decision': chain['bridge']['bridge_decision'],
        'context_mode': chain['context_mode'],
        'selected_context': chain['downstream_packet']['selected_context'],
        'context_tokens_est': chain['downstream_packet']['context_tokens_est'],
        'candidate_skills': chain['downstream_packet']['candidate_skills'],
        'source_command': chain['command'],
        'config_epoch': chain['ledger_row'].get('config_epoch'),
        'stale_session': chain['ledger_row'].get('stale_session'),
        'task_id': chain['ledger_row'].get('task_id'),
        'run_id': chain['ledger_row'].get('run_id'),
        'result_class': chain['ledger_row'].get('result_class'),
        'ledger_fields': {
            'bridge_decision': chain['ledger_row']['bridge_decision'],
            'bridge_mode': chain['ledger_row']['bridge_mode'],
            'bridge_savings_rate_est': chain['ledger_row']['bridge_savings_rate_est'],
            'downstream_context_mode': chain['ledger_row']['downstream_context_mode'],
            'downstream_context_tokens_est': chain['ledger_row']['downstream_context_tokens_est'],
            'config_epoch': chain['ledger_row'].get('config_epoch'),
            'stale_session': chain['ledger_row'].get('stale_session'),
            'task_id': chain['ledger_row'].get('task_id'),
            'run_id': chain['ledger_row'].get('run_id'),
            'result_class': chain['ledger_row'].get('result_class'),
        },
        'note': 'Runtime shim packet for OpenClaw runtime hook integration with config_epoch / stale_session awareness.'
    }
    return {'chain': chain, 'packet': packet}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--task', required=True)
    parser.add_argument('--command', required=True)
    parser.add_argument('--cwd', default='.')
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA))
    parser.add_argument('--config-epoch', default='epoch-unknown')
    parser.add_argument('--stale-session', action='store_true')
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()

    result = build_runtime_shim_packet(
        args.task,
        args.command,
        args.cwd,
        Path(args.data_dir).resolve(),
        config_epoch=args.config_epoch,
        stale_session=args.stale_session,
    )
    if args.write_out:
        Path(args.write_out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
