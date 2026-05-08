#!/usr/bin/env python3
import argparse
import json
import tempfile
from pathlib import Path

from governor_runtime_shim import build_runtime_shim_packet


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--task', required=True)
    parser.add_argument('--command', required=True)
    parser.add_argument('--cwd', default='.')
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as td:
        result = build_runtime_shim_packet(args.task, args.command, args.cwd, Path(td))
        packet = result['packet']
        required_fields = [
            'runtime_hook_version',
            'task_text',
            'template',
            'bridge_decision',
            'context_mode',
            'selected_context',
            'context_tokens_est',
            'candidate_skills',
            'source_command',
            'ledger_fields',
        ]
        missing = [f for f in required_fields if f not in packet]
        assert not missing, {'missing_fields': missing, 'packet': packet}

        ledger_fields = packet['ledger_fields']
        for key in ['bridge_decision', 'bridge_mode', 'bridge_savings_rate_est', 'downstream_context_mode', 'downstream_context_tokens_est']:
            assert key in ledger_fields, {'missing_ledger_field': key, 'ledger_fields': ledger_fields}

        payload = {
            'ok': True,
            'packet_fields_ok': True,
            'bridge_decision': packet['bridge_decision'],
            'context_mode': packet['context_mode'],
            'context_tokens_est': packet['context_tokens_est'],
            'ledger_fields': ledger_fields,
            'note': 'Pilot metrics validator: checks shim packet shape before outer runtime integration.'
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
