---
description: 定义共享核心与各 workspace 适配层之间的职责边界，避免把运行态状态错误上提到 shared core。
---

# Shared vs Workspace Boundary

## Promote to Shared Core

Keep these in `/root/.openclaw/skills/orchestration-frontdoor-shared/`:
- reusable orchestration semantics
- script behavior that should match across agents
- regression fixtures and golden examples
- reference docs describing queue/runtime/subagent flows
- installer tooling that stamps thin adapters into multiple workspaces
- shared-root release metadata (`VERSION`, release/governance manifests, release runbook)

## Keep in Workspace Adapters

Keep these in each `workspace-*/skills/orchestration-frontdoor/` and `workspace-*/skills/long-task-skill/` adapter:
- the trigger-facing `SKILL.md` for that workspace
- thin wrapper scripts that preserve `skills/orchestration-frontdoor/scripts/...` compatibility paths and `skills/long-task-skill/scripts/...` discoverability paths
- local profile mirrors copied from the shared root, including release/governance manifests

## Keep in Workspace Runtime State

Do **not** move these into the shared core:
- `tasks/QUEUE.md`
- `tasks/RUNTIME_TASKS.md`
- `SESSION-STATE.md`
- `HEARTBEAT.md`
- `memory/` and agent-specific docs
- task titles / delivery habits that are only meaningful for one agent
- generated task runtime state such as `subagent-launcher-state-*.json`, `subagent-progress-state-*.json`, `subagent-closeout-state-*.json`, and `subagent-task-ledger-*.json`

## Shared Read Model

`task-ledger-v1` is the shared-core **read model**, not a shared-core runtime state store.
The ledger file still lives inside each workspace `tasks/` directory, but its schema / projection logic are owned by the shared core.

## Minimal Independent Version Boundary

The shared root is still a live directory, not yet a standalone package repository.
But it now owns a minimal independent version surface:
- `VERSION` → human-fast shared-root version
- `profiles/shared-core-release.json` → release identity + compatibility + rollback pointer
- `profiles/shared-core-governance.json` → exact fingerprint / drift pin

That means the workspace no longer pins only an anonymous live fingerprint.
It pins a release-bearing shared root whose behavior still lives outside workspace git.

## Practical Rule

When changing **behavior**, edit the shared core.
When preserving an existing **workspace entrypoint**, edit the workspace adapter.
When recording an actual task's **live state**, edit the workspace runtime files.
When changing the **shared-root release identity**, update the shared version surface and then resync adapters.

## Governance Contract

Boundary alone is not enough; pair it with:
- `references/shared-governance.md`
- `references/shared-release.md`

Those documents define the fingerprint pin, the wrapper-only adapter rule, the release identity, and the sync / rollback commands that keep workspace adapters aligned with the shared source-of-truth.
