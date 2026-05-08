#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'run_rtk_governor_stress.py'
DATA = ROOT / 'data' / 'rtk-governor-stress.json'


def main():
    out = subprocess.check_output(['python3', str(SCRIPT)], text=True)
    payload = json.loads(out)
    assert payload['total_cases'] >= 5, payload
    assert payload['proxy_applied_count'] >= 3, payload
    assert payload['proxy_skipped_count'] >= 1, payload
    assert payload['avg_savings_when_applied'] > 0.15, payload
    assert payload['overall_estimated_savings'] > 0.15, payload
    assert payload['shadow_alignment_rate'] is not None, payload
    assert DATA.exists(), DATA
    file_payload = json.loads(DATA.read_text(encoding='utf-8'))
    assert file_payload['total_cases'] == payload['total_cases'], file_payload
    print(json.dumps({'ok': True, 'payload': payload}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
