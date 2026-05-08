#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'hook_layer_patch_dry_run.py'


def main():
    out = subprocess.check_output(['python3', str(SCRIPT)], text=True)
    payload = json.loads(out)
    assert payload['dry_run'] is True, payload
    assert payload['ready_for_hook_layer_pilot_patch'] is True, payload
    assert payload['files']['compact']['ready'] is True, payload
    assert payload['files']['before_tool']['ready'] is True, payload
    assert payload['target_scope']['agent_allow'] == 'tech-explorer-agent', payload
    print(json.dumps({'ok': True, 'payload': payload}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
