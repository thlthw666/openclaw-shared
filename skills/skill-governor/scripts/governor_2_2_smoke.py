#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path('/root/.openclaw/workspace-tech-explorer-agent')
TASK = ROOT / 'tasks' / 'governor-2.2-master-task.json'
SCRIPTS = ROOT / 'skills' / 'skill-governor' / 'scripts'


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    auto = run_json(['python3', str(SCRIPTS / 'governor_auto_advance.py'), '--task', str(TASK)])
    accept = run_json(['python3', str(SCRIPTS / 'governor_acceptance_runner.py'), '--task', str(TASK)])
    bridge = run_json(['python3', str(SCRIPTS / 'runtime_event_bridge.py'), '--task', str(TASK), '--event-json', json.dumps({'type': 'model_chain_fault', 'workorder_id': 'E3'}, ensure_ascii=False)])
    result = {
        'auto': auto,
        'accept': accept,
        'bridge': bridge,
        'ok': True,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
