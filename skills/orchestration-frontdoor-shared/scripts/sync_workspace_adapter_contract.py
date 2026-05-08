#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from install_workspace_adapter import ADAPTER_SKILL_NAMES

CORE_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = CORE_ROOT / 'scripts'
PROFILES_DIR = CORE_ROOT / 'profiles'
REFERENCES_DIR = CORE_ROOT / 'references'
VERSION_FILE = CORE_ROOT / 'VERSION'
MANIFEST_NAME = 'shared-core-governance.json'
RELEASE_MANIFEST_NAME = 'shared-core-release.json'
CONTRACT_VERSION = 'shared-core-governance-v1'
RELEASE_CONTRACT_VERSION = 'shared-core-release-v1'
WRAPPER_GENERATION = 'thin-runpy-wrapper-v1'
SHARED_ROOT_VERSION = '0.45.0'
SHARED_ROOT_RELEASE_ID = 'orchestration-frontdoor-shared-0.45.0'
PREVIOUS_RELEASE_ID = 'legacy-live-fingerprint-fb42c12156f488efcdf38a240c5eb73f8140b4b1cf9803676de0b49133ac8f96'
RELEASE_DATE = '2026-03-25'
EXCLUDED_SHARED_SCRIPTS = {'install_workspace_adapter.py'}
GENERATED_PROFILE_NAMES = {MANIFEST_NAME, RELEASE_MANIFEST_NAME}
MANAGED_REFERENCE_PATHS = [
    CORE_ROOT / 'SKILL.md',
    REFERENCES_DIR / 'shared-boundary.md',
    REFERENCES_DIR / 'shared-governance.md',
    REFERENCES_DIR / 'shared-release.md',
]
WRAPPER_TEMPLATE = """#!/usr/bin/env python3
from pathlib import Path
import runpy
import sys

TARGET = Path({target!r})
if not TARGET.exists():
    raise SystemExit(f\"shared orchestration-frontdoor script missing: {{TARGET}}\")

SHARED_SCRIPTS = str(TARGET.parent)
LOCAL_SCRIPTS = str(Path(__file__).resolve().parent)
if SHARED_SCRIPTS not in sys.path:
    sys.path.insert(0, SHARED_SCRIPTS)
while LOCAL_SCRIPTS in sys.path:
    sys.path.remove(LOCAL_SCRIPTS)

runpy.run_path(str(TARGET), run_name=\"__main__\")
"""


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def rel(path: Path) -> str:
    return path.relative_to(CORE_ROOT).as_posix()


def iter_managed_scripts() -> list[Path]:
    return sorted(
        path for path in SCRIPTS_DIR.glob('*.py')
        if path.name not in EXCLUDED_SHARED_SCRIPTS
    )


def build_wrapper_text(target: Path) -> str:
    return WRAPPER_TEMPLATE.format(target=str(target.resolve()))


def build_version_text() -> str:
    return f'{SHARED_ROOT_VERSION}\n'


def build_shared_manifest() -> dict:
    scripts = []
    for path in iter_managed_scripts():
        scripts.append({
            'path': rel(path),
            'sha256': sha256_bytes(path.read_bytes()),
        })

    profiles = []
    for path in sorted(PROFILES_DIR.glob('*.json')):
        if path.name in GENERATED_PROFILE_NAMES:
            continue
        profiles.append({
            'path': rel(path),
            'sha256': sha256_bytes(path.read_bytes()),
        })

    references = []
    for path in MANAGED_REFERENCE_PATHS:
        references.append({
            'path': rel(path),
            'sha256': sha256_bytes(path.read_bytes()),
        })

    metadata = [{
        'path': rel(VERSION_FILE),
        'sha256': sha256_bytes(VERSION_FILE.read_bytes()),
    }]

    fingerprint_lines = [
        f"{entry['path']}:{entry['sha256']}"
        for entry in [*scripts, *profiles, *references, *metadata]
    ]
    fingerprint = sha256_text('\n'.join(fingerprint_lines))

    return {
        'contract_version': CONTRACT_VERSION,
        'source_of_truth': {
            'core_root': str(CORE_ROOT),
            'behavior_owner': str(SCRIPTS_DIR),
            'rule': 'Edit behavior in the shared core; workspace adapters keep wrapper entrypoints plus copied profile mirrors only.',
        },
        'adapter_policy': {
            'skills': list(ADAPTER_SKILL_NAMES),
            'script_mode': 'all_shared_wrappers',
            'wrapper_generation': WRAPPER_GENERATION,
            'profile_mode': 'copy_shared_profiles',
        },
        'version_semantics': {
            'schema': 'shared-root-semver-v1',
            'version_file': rel(VERSION_FILE),
            'shared_root_version': SHARED_ROOT_VERSION,
            'release_id': SHARED_ROOT_RELEASE_ID,
            'release_contract_version': RELEASE_CONTRACT_VERSION,
            'release_manifest_path': f'profiles/{RELEASE_MANIFEST_NAME}',
            'previous_release_id': PREVIOUS_RELEASE_ID,
        },
        'shared_core_fingerprint': fingerprint,
        'shared_scripts': scripts,
        'shared_profiles': profiles + [
            {
                'path': f'profiles/{RELEASE_MANIFEST_NAME}',
                'generated': True,
            },
            {
                'path': f'profiles/{MANIFEST_NAME}',
                'generated': True,
            },
        ],
        'shared_references': references,
        'shared_root_metadata': metadata,
        'sync_commands': {
            'check': f"python3 {SCRIPTS_DIR / 'sync_workspace_adapter_contract.py'} <workspace>",
            'write': f"python3 {SCRIPTS_DIR / 'sync_workspace_adapter_contract.py'} <workspace> --write",
        },
    }


def build_release_manifest(manifest_payload: dict) -> dict:
    return {
        'release_contract_version': RELEASE_CONTRACT_VERSION,
        'release_id': SHARED_ROOT_RELEASE_ID,
        'shared_root_version': SHARED_ROOT_VERSION,
        'release_date': RELEASE_DATE,
        'release_channel': 'live',
        'previous_release_id': PREVIOUS_RELEASE_ID,
        'governance_contract_version': manifest_payload['contract_version'],
        'governance_manifest_path': f'profiles/{MANIFEST_NAME}',
        'shared_core_fingerprint': manifest_payload['shared_core_fingerprint'],
        'compatibility_boundary': {
            'adapter_script_mode': manifest_payload['adapter_policy']['script_mode'],
            'wrapper_generation': manifest_payload['adapter_policy']['wrapper_generation'],
            'managed_adapter_skills': list(ADAPTER_SKILL_NAMES),
            'required_profile_copies': [
                MANIFEST_NAME,
                RELEASE_MANIFEST_NAME,
            ],
            'workspace_runtime_boundary': [
                'tasks/',
                'SESSION-STATE.md',
                'memory/',
                'generated subagent state under tasks/',
            ],
            'behavior_edit_rule': manifest_payload['source_of_truth']['rule'],
        },
        'release_contract': {
            'check': manifest_payload['sync_commands']['check'],
            'write': manifest_payload['sync_commands']['write'],
            'notes': 'Adapters are pinned to both the governance fingerprint and this release identity.',
        },
        'rollback_contract': {
            'rollback_model': 'restore-shared-root-then-resync-workspace',
            'target_release_id': PREVIOUS_RELEASE_ID,
            'workspace_resync_command': manifest_payload['sync_commands']['write'],
            'shared_restore_required': True,
            'runbook': 'references/shared-release.md#rollback-contract',
        },
        'artifacts': {
            'version_file': rel(VERSION_FILE),
            'release_notes': 'references/shared-release.md',
            'shared_boundary': 'references/shared-boundary.md',
            'shared_governance': 'references/shared-governance.md',
        },
    }


def manifest_text(manifest: dict) -> str:
    return json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'


def load_expected_profiles(manifest_payload: dict, release_payload: dict) -> dict[str, str]:
    payload = {}
    for path in sorted(PROFILES_DIR.glob('*.json')):
        if path.name in GENERATED_PROFILE_NAMES:
            continue
        payload[path.name] = path.read_text(encoding='utf-8')
    payload[RELEASE_MANIFEST_NAME] = manifest_text(release_payload)
    payload[MANIFEST_NAME] = manifest_text(manifest_payload)
    return payload


def load_expected_scripts() -> dict[str, str]:
    return {
        path.name: build_wrapper_text(path)
        for path in iter_managed_scripts()
    }


def classify_script(text: str) -> str:
    if 'runpy.run_path(str(TARGET), run_name="__main__")' in text:
        return 'wrapper'
    return 'local-copy'


def check_adapter(adapter_root: Path, expected_scripts: dict[str, str], expected_profiles: dict[str, str]) -> dict:
    scripts_dir = adapter_root / 'scripts'
    profiles_dir = adapter_root / 'profiles'
    drift: list[dict] = []

    current_scripts = {path.name: path for path in sorted(scripts_dir.glob('*.py'))} if scripts_dir.exists() else {}
    current_profiles = {path.name: path for path in sorted(profiles_dir.glob('*.json'))} if profiles_dir.exists() else {}

    for name, expected in expected_scripts.items():
        path = current_scripts.get(name)
        if path is None:
            drift.append({'path': f'scripts/{name}', 'status': 'missing_script'})
            continue
        current = path.read_text(encoding='utf-8')
        if current != expected:
            drift.append({
                'path': f'scripts/{name}',
                'status': 'wrapper_mismatch',
                'current_mode': classify_script(current),
            })

    for name in sorted(set(current_scripts) - set(expected_scripts)):
        drift.append({'path': f'scripts/{name}', 'status': 'unexpected_script'})

    for name, expected in expected_profiles.items():
        path = current_profiles.get(name)
        if path is None:
            drift.append({'path': f'profiles/{name}', 'status': 'missing_profile'})
            continue
        current = path.read_text(encoding='utf-8')
        if current != expected:
            drift.append({'path': f'profiles/{name}', 'status': 'profile_mismatch'})

    return {
        'adapter_root': str(adapter_root),
        'script_count': len(expected_scripts),
        'profile_count': len(expected_profiles),
        'drift': drift,
        'ok': not drift,
    }


def write_if_changed(path: Path, content: str, *, executable: bool = False) -> bool:
    current = path.read_text(encoding='utf-8') if path.exists() else None
    if current == content:
        if executable:
            path.chmod(0o755)
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
    if executable:
        path.chmod(0o755)
    return True


def sync_adapter(adapter_root: Path, expected_scripts: dict[str, str], expected_profiles: dict[str, str]) -> dict:
    written_scripts = []
    written_profiles = []
    scripts_dir = adapter_root / 'scripts'
    profiles_dir = adapter_root / 'profiles'
    scripts_dir.mkdir(parents=True, exist_ok=True)
    profiles_dir.mkdir(parents=True, exist_ok=True)

    for name, content in expected_scripts.items():
        path = scripts_dir / name
        if write_if_changed(path, content, executable=True):
            written_scripts.append(str(path))

    for name, content in expected_profiles.items():
        path = profiles_dir / name
        if write_if_changed(path, content):
            written_profiles.append(str(path))

    return {
        'written_scripts': written_scripts,
        'written_profiles': written_profiles,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Check or sync orchestration-frontdoor workspace adapters against the shared core contract')
    parser.add_argument('workspace', nargs='+', help='Workspace root(s) to check or sync')
    parser.add_argument('--write', action='store_true', help='Rewrite adapter scripts to shared wrappers and copy shared profile manifests')
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    manifest_payload = build_shared_manifest()
    release_payload = build_release_manifest(manifest_payload)
    expected_profiles = load_expected_profiles(manifest_payload, release_payload)
    expected_scripts = load_expected_scripts()
    shared_manifest_path = PROFILES_DIR / MANIFEST_NAME
    shared_release_manifest_path = PROFILES_DIR / RELEASE_MANIFEST_NAME

    shared_artifacts_written = {
        str(VERSION_FILE): False,
        str(shared_release_manifest_path): False,
        str(shared_manifest_path): False,
    }
    if args.write:
        shared_artifacts_written[str(VERSION_FILE)] = write_if_changed(VERSION_FILE, build_version_text())
        shared_artifacts_written[str(shared_release_manifest_path)] = write_if_changed(shared_release_manifest_path, expected_profiles[RELEASE_MANIFEST_NAME])
        shared_artifacts_written[str(shared_manifest_path)] = write_if_changed(shared_manifest_path, expected_profiles[MANIFEST_NAME])

    workspaces = []
    all_ok = True
    for raw in args.workspace:
        workspace_root = Path(raw).expanduser().resolve()
        adapter_results = {}
        sync_results = {}
        for skill_name in ADAPTER_SKILL_NAMES:
            adapter_root = workspace_root / 'skills' / skill_name
            if args.write:
                sync_results[skill_name] = sync_adapter(adapter_root, expected_scripts, expected_profiles)
            adapter_results[skill_name] = check_adapter(adapter_root, expected_scripts, expected_profiles)
            all_ok = all_ok and adapter_results[skill_name]['ok']

        workspaces.append({
            'workspace_root': str(workspace_root),
            'adapters': adapter_results,
            'writes': sync_results,
        })

    payload = {
        'ok': all_ok,
        'mode': 'write' if args.write else 'check',
        'contract_version': CONTRACT_VERSION,
        'release_contract_version': RELEASE_CONTRACT_VERSION,
        'release_id': SHARED_ROOT_RELEASE_ID,
        'shared_root_version': SHARED_ROOT_VERSION,
        'shared_core_fingerprint': manifest_payload['shared_core_fingerprint'],
        'shared_version_file': str(VERSION_FILE),
        'shared_release_manifest_path': str(shared_release_manifest_path),
        'shared_manifest_path': str(shared_manifest_path),
        'shared_artifacts_written': shared_artifacts_written,
        'workspaces': workspaces,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if all_ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
