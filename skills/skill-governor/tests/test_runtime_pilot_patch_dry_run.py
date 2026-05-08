#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'runtime_pilot_patch_dry_run.py'
RUNTIME = '/usr/lib/node_modules/openclaw/dist/reply-Dc-Y3T7i.js'


def main():
    out = subprocess.check_output(['python3', str(SCRIPT), '--runtime', RUNTIME], text=True)
    payload = json.loads(out)

    manifest = payload['manifest']
    preview = payload['preview']

    assert manifest['exists'] is True, payload
    assert manifest['ready_for_pilot_patch'] is True, payload
    assert preview['dry_run'] is True, payload
    assert preview['backup_required'] is True, payload
    assert preview['target_scope']['agent_allow'] == 'tech-explorer-agent', payload
    assert preview['target_scope']['fail_open'] is True, payload
    assert len(preview['insertion_plan']) >= 3, payload
    assert preview['apply_blockers'] == [], payload

    print(json.dumps({'ok': True, 'payload': payload}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
