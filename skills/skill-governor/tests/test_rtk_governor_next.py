#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def run_json(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    # 1) sessions_history strategy should no longer be negative on repetitive short history
    stress = run_json(['python3', str(SCRIPTS / 'run_rtk_governor_stress.py')])
    session_case = next(r for r in stress['results'] if r['name'] == 'algorithmic-session-history')
    assert session_case['hook']['savings_rate_est'] >= 0, session_case

    # 2) pre-exec bridge should choose compressed for high-yield command
    bridge_find = run_json(['python3', str(SCRIPTS / 'governor_preexec_bridge.py'), '--command', 'find skills -maxdepth 3 -type f | sort', '--cwd', str(ROOT.parents[1])])
    assert bridge_find['should_proxy'] is True, bridge_find
    assert bridge_find['bridge_decision'] == 'compressed_context', bridge_find
    assert bridge_find['selected_context'], bridge_find

    # 3) pre-exec bridge should choose raw for low-yield command
    bridge_git = run_json(['python3', str(SCRIPTS / 'governor_preexec_bridge.py'), '--command', 'git status --short', '--cwd', str(ROOT.parents[1])])
    assert bridge_git['bridge_decision'] == 'raw_context', bridge_git
    assert bridge_git['should_proxy'] is False, bridge_git

    print(json.dumps({
        'ok': True,
        'sessions_history_savings': session_case['hook']['savings_rate_est'],
        'bridge_find': bridge_find,
        'bridge_git': bridge_git,
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
