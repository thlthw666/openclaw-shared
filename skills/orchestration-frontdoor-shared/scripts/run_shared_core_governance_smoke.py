#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYNC = ROOT / 'scripts' / 'sync_workspace_adapter_contract.py'
MANIFEST_NAME = 'shared-core-governance.json'


def run(cmd):
    return subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)


def parse_json(stdout: str):
    return json.loads(stdout)


def main():
    temp_workspace = Path(tempfile.mkdtemp(prefix='shared-core-governance-smoke-'))
    legacy_adapter = temp_workspace / 'skills' / 'orchestration-frontdoor' / 'scripts'
    legacy_adapter.mkdir(parents=True, exist_ok=True)
    (legacy_adapter / 'subagent_visible_bridge.py').write_text('# stale local copy\n', encoding='utf-8')

    write_proc = run(['python3', str(SYNC), str(temp_workspace), '--write'])
    if write_proc.returncode != 0:
        raise RuntimeError(f'write sync failed\nstdout:\n{write_proc.stdout}\nstderr:\n{write_proc.stderr}')
    write_payload = parse_json(write_proc.stdout)
    if not write_payload.get('ok'):
        raise RuntimeError(f'write sync reported non-ok payload: {json.dumps(write_payload, ensure_ascii=False, indent=2)}')

    check_proc = run(['python3', str(SYNC), str(temp_workspace)])
    if check_proc.returncode != 0:
        raise RuntimeError(f'post-write check failed\nstdout:\n{check_proc.stdout}\nstderr:\n{check_proc.stderr}')
    check_payload = parse_json(check_proc.stdout)
    if not check_payload.get('ok'):
        raise RuntimeError(f'post-write check reported drift: {json.dumps(check_payload, ensure_ascii=False, indent=2)}')

    manifest_path = temp_workspace / 'skills' / 'orchestration-frontdoor' / 'profiles' / MANIFEST_NAME
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest.get('contract_version') != 'shared-core-governance-v1':
        raise RuntimeError(f'unexpected manifest contract version: {json.dumps(manifest, ensure_ascii=False, indent=2)}')

    wrapper_path = temp_workspace / 'skills' / 'orchestration-frontdoor' / 'scripts' / 'subagent_visible_bridge.py'
    wrapper_text = wrapper_path.read_text(encoding='utf-8')
    if 'runpy.run_path(str(TARGET), run_name="__main__")' not in wrapper_text:
        raise RuntimeError('orchestration-frontdoor wrapper was not regenerated as a shared wrapper')

    wrapper_path.write_text(wrapper_text + '\n# drift\n', encoding='utf-8')
    drift_proc = run(['python3', str(SYNC), str(temp_workspace)])
    if drift_proc.returncode == 0:
        raise RuntimeError(f'drift check unexpectedly passed\nstdout:\n{drift_proc.stdout}\nstderr:\n{drift_proc.stderr}')
    drift_payload = parse_json(drift_proc.stdout)
    drift_items = drift_payload['workspaces'][0]['adapters']['orchestration-frontdoor']['drift']
    if not any(item.get('path') == 'scripts/subagent_visible_bridge.py' and item.get('status') == 'wrapper_mismatch' for item in drift_items):
        raise RuntimeError(f'drift payload did not report wrapper mismatch: {json.dumps(drift_payload, ensure_ascii=False, indent=2)}')

    print(json.dumps({
        'ok': True,
        'shared_core_fingerprint': check_payload.get('shared_core_fingerprint'),
        'manifest_path': str(manifest_path),
        'drift_status': 'wrapper_mismatch_detected',
        'temp_workspace': str(temp_workspace),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
