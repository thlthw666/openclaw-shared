#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYNC = ROOT / 'scripts' / 'sync_workspace_adapter_contract.py'
VERSION_FILE = ROOT / 'VERSION'
GOVERNANCE_MANIFEST = 'shared-core-governance.json'
RELEASE_MANIFEST = 'shared-core-release.json'
EXPECTED_VERSION = VERSION_FILE.read_text(encoding='utf-8').strip()
EXPECTED_RELEASE_ID = f'orchestration-frontdoor-shared-{EXPECTED_VERSION}'


def run(cmd):
    return subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)


def parse_json(stdout: str):
    return json.loads(stdout)


def main():
    temp_workspace = Path(tempfile.mkdtemp(prefix='shared-core-release-smoke-'))

    write_proc = run(['python3', str(SYNC), str(temp_workspace), '--write'])
    if write_proc.returncode != 0:
        raise RuntimeError(f'release sync write failed\nstdout:\n{write_proc.stdout}\nstderr:\n{write_proc.stderr}')
    write_payload = parse_json(write_proc.stdout)
    if not write_payload.get('ok'):
        raise RuntimeError(f'release sync write reported non-ok payload: {json.dumps(write_payload, ensure_ascii=False, indent=2)}')

    release_path = temp_workspace / 'skills' / 'orchestration-frontdoor' / 'profiles' / RELEASE_MANIFEST
    governance_path = temp_workspace / 'skills' / 'orchestration-frontdoor' / 'profiles' / GOVERNANCE_MANIFEST
    release_manifest = json.loads(release_path.read_text(encoding='utf-8'))
    governance_manifest = json.loads(governance_path.read_text(encoding='utf-8'))

    if release_manifest.get('release_contract_version') != 'shared-core-release-v1':
        raise RuntimeError(f'unexpected release contract version: {json.dumps(release_manifest, ensure_ascii=False, indent=2)}')
    if release_manifest.get('shared_root_version') != EXPECTED_VERSION:
        raise RuntimeError(f'unexpected shared root version: {json.dumps(release_manifest, ensure_ascii=False, indent=2)}')
    if release_manifest.get('release_id') != EXPECTED_RELEASE_ID:
        raise RuntimeError(f'unexpected release id: {json.dumps(release_manifest, ensure_ascii=False, indent=2)}')
    if governance_manifest.get('version_semantics', {}).get('release_manifest_path') != f'profiles/{RELEASE_MANIFEST}':
        raise RuntimeError(f'governance manifest did not pin release manifest path: {json.dumps(governance_manifest, ensure_ascii=False, indent=2)}')
    if release_manifest.get('shared_core_fingerprint') != governance_manifest.get('shared_core_fingerprint'):
        raise RuntimeError('release manifest fingerprint does not match governance manifest fingerprint')

    check_proc = run(['python3', str(SYNC), str(temp_workspace)])
    if check_proc.returncode != 0:
        raise RuntimeError(f'post-write release check failed\nstdout:\n{check_proc.stdout}\nstderr:\n{check_proc.stderr}')

    release_path.write_text(release_path.read_text(encoding='utf-8') + '\n', encoding='utf-8')
    drift_proc = run(['python3', str(SYNC), str(temp_workspace)])
    if drift_proc.returncode == 0:
        raise RuntimeError(f'release drift check unexpectedly passed\nstdout:\n{drift_proc.stdout}\nstderr:\n{drift_proc.stderr}')
    drift_payload = parse_json(drift_proc.stdout)
    drift_items = drift_payload['workspaces'][0]['adapters']['orchestration-frontdoor']['drift']
    if not any(item.get('path') == f'profiles/{RELEASE_MANIFEST}' and item.get('status') == 'profile_mismatch' for item in drift_items):
        raise RuntimeError(f'release drift payload did not report profile mismatch: {json.dumps(drift_payload, ensure_ascii=False, indent=2)}')

    print(json.dumps({
        'ok': True,
        'release_id': release_manifest['release_id'],
        'shared_root_version': release_manifest['shared_root_version'],
        'shared_core_fingerprint': release_manifest['shared_core_fingerprint'],
        'drift_status': 'release_profile_mismatch_detected',
        'temp_workspace': str(temp_workspace),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
