---
description: 共享核心的版本治理、同步契约与漂移检查规则，用于保证各 workspace adapter 与 shared source 保持一致。
---

# Shared Core Governance Contract

## Goal

Prevent the `orchestration-frontdoor` chain from falling back into the old half-engineering state:
- workspace adapter already merged
- shared core patched by hand
- no durable version stamp / sync ritual / drift proof

This contract makes the shared core the explicit **source-of-truth** and makes adapter drift observable.
Phase45 adds a thin release layer on top so the shared root also has an explicit version identity.

## Source-of-Truth Rule

- **Behavior lives in the shared core**: `/root/.openclaw/skills/orchestration-frontdoor-shared/scripts/`
- **Workspace adapters only expose entrypoints**:
  - `skills/orchestration-frontdoor/scripts/*.py`
  - `skills/long-task-skill/scripts/*.py`
- Adapter scripts should be **thin wrappers only**. If a workspace script contains real logic, that is drift.
- Shared profile mirrors are copied from `/root/.openclaw/skills/orchestration-frontdoor-shared/profiles/` into each adapter.

## Pinning Layers

### Governance pin
The lower-level pin is `profiles/shared-core-governance.json`.

It records:
- `contract_version`
- `shared_core_fingerprint`
- adapter policy (`all_shared_wrappers`)
- exact shared scripts / profiles / references / metadata used to compute that fingerprint
- the release manifest path and current shared-root version semantics

### Release pin
The higher-level release identity is `profiles/shared-core-release.json`.

It records:
- `release_id`
- `shared_root_version`
- `release_contract_version`
- compatibility boundary
- rollback contract pointer
- the governance fingerprint that this release resolves to

### Human-fast stamp
`VERSION` is the quickest shared-root version lookup.

Together these three layers mean the shared root is no longer only a live directory with a fingerprint; it now has a small but explicit version surface.

## Sync / Drift Commands

Check one workspace:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent
```

Rewrite wrappers + refresh copied profiles:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent \
  --write
```

What `--write` does:
- rewrites adapter `scripts/*.py` into shared wrappers
- refreshes copied profile JSON (including `shared-core-governance.json` and `shared-core-release.json`)
- leaves workspace runtime state (`tasks/`, `SESSION-STATE.md`, `memory/`) untouched

What check mode enforces:
- every managed adapter script exists
- every managed adapter script is the expected shared wrapper
- every copied shared profile exists and matches the shared copy
- drift is surfaced as `missing_*`, `wrapper_mismatch`, or `profile_mismatch`

## Expected Workflow

When changing orchestration behavior:
1. edit shared core scripts / references / version stamp as needed
2. run targeted smokes in the shared core
3. run `sync_workspace_adapter_contract.py <workspace> --write`
4. run `sync_workspace_adapter_contract.py <workspace>` to verify zero drift
5. commit the workspace-side wrapper/profile updates together with the report / memory updates

When crossing a release boundary:
1. update `VERSION`
2. update the release constants / release manifest source
3. regenerate shared manifests via `--write`
4. rerun release smoke + governance smoke
5. record the release id in the report / closeout

## Why This Is Minimal But Real

This does **not** invent a new installer or move runtime state into shared storage.
It adds the smallest useful governance loop:
- explicit source-of-truth
- explicit fingerprint pin
- explicit release identity
- explicit sync step
- explicit drift check

That is enough to stop silent shared/workspace divergence from reappearing while giving the shared root its own minimal version semantics.
