---
description: shared core 的 release id、兼容边界与 rollback runbook，定义如何版本化与回滚。
---

# Shared Root Release / Rollback Contract

## Goal

Phase44 solved **silent drift** between the shared core and workspace adapters.
Phase45 adds the next minimal layer: the shared root now carries an explicit **release identity** instead of being only a live directory pinned by a raw fingerprint.

This is intentionally smaller than a full standalone repository or package registry.
It is still a real release contract because it defines:
- a version schema
- a release id
- a compatibility boundary
- a workspace pin surface
- a rollback runbook

## Version Schema

Current shared-root version semantics:
- version file: `VERSION`
- manifest file: `profiles/shared-core-release.json`
- governance pin: `profiles/shared-core-governance.json`

### Rules
- `VERSION` is the human-fast stamp for the live shared root.
- `shared-core-release.json` is the machine-readable release identity.
- `shared-core-governance.json` remains the lower-level drift / fingerprint contract.
- Workspace adapters are considered pinned only when both generated profile copies match the shared source.

## Release Identity

The first explicit shared-root release is:
- `release_id = orchestration-frontdoor-shared-0.45.0`
- `shared_root_version = 0.45.0`
- `release_contract_version = shared-core-release-v1`

This release still points at a live shared directory, but it is no longer anonymous.
Adapters can now say which shared-root release they are pinned to, not only which fingerprint they happened to copy.

## Compatibility Boundary

A workspace adapter is compatible with this release only if all of the following remain true:
- adapter scripts stay `all_shared_wrappers`
- wrapper generation stays `thin-runpy-wrapper-v1`
- behavior edits happen in `/root/.openclaw/skills/orchestration-frontdoor-shared/scripts/`
- workspace runtime state stays local (`tasks/`, `SESSION-STATE.md`, `memory/`, generated task state files)
- copied profile mirrors include:
  - `profiles/shared-core-governance.json`
  - `profiles/shared-core-release.json`

If any of those boundaries change, treat it as a new release boundary and stamp a new shared-root version.

## Release Contract

### Check a workspace
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent
```

### Rewrite adapters to the current shared release
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent \
  --write
```

### What a release means here
A release is valid only when:
1. shared scripts / docs / version file define one consistent fingerprint
2. `shared-core-governance.json` reflects that fingerprint
3. `shared-core-release.json` reflects that release id / version / compatibility boundary
4. workspace adapters copy both manifests and pass drift check
5. release smoke proves adapters pin to the release manifest, not just bare wrappers

## Rollback Contract

This environment is **not yet** a full immutable artifact repository.
So rollback is defined as **restore the desired shared-root state, then resync adapters**.

### Rollback steps
1. Restore the shared root files to the desired prior release state.
   - today, that may come from git history, manual backup, or another trusted snapshot
2. Ensure `VERSION` and `profiles/shared-core-release.json` describe that target release
3. Run adapter resync:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent \
  --write
```
4. Re-run release / governance smokes
5. Commit the refreshed workspace-side wrapper/profile mirrors and report the rollback target release id

### Rollback boundary
- Shared behavior restore happens in the shared root
- Workspace rollback is only the resync + repin step
- Runtime task files are **not** part of release rollback

## Why This Is Minimal But Real

This still stops short of a separate repo, tag server, or artifact store.
But it already upgrades the shared root from:
- “live directory with governance”

to:
- “live directory with explicit version semantics, release identity, compatibility boundary, and rollback runbook”

That is the smallest non-destructive step that creates an independent version surface without pretending the platform is more productized than it is.
