---
description: 任务台账的读取模型与状态推进规则，用于跨会话追踪 accepted/running/completed/failed。
---

# task-ledger-v1

## Goal

`task-ledger-v1` is the **single readable truth source** for one long-task handoff.
It does **not** replace queue / progress / closeout / runtime / visible writes.
Instead, it folds those independent write surfaces into one stable read-model.

## Source Surfaces

The shared runners continue writing to:
- `tasks/QUEUE.md`
- `tasks/subagent-progress-state-*.json`
- `tasks/subagent-closeout-state-*.json`
- runtime registry (`~/.openclaw/subagents/runs.json`)
- `visible_broadcast` inside launcher-state
- `surface_consistency` / `done_authority`

`task-ledger-v1` reads those signals from launcher-state and projects them into:
- `tasks/subagent-task-ledger-*.json` (derived path from launcher-state)
- `launcher_state.task_ledger` (small pointer / summary)

## What the Ledger Contains

- **identity**: title, agent, parent / child session ids, run id
- **sources**: file paths and visible-broadcast signatures
- **current**: lifecycle state, queue state, current milestone, closeout/runtime/visible booleans
- **signals**: normalized queue / progress / closeout / runtime / visible / surface projections
- **timeline**: ordered lifecycle events (`launch`, `progress`, `closeout`, `runtime_consistency`, `surface_consistency`, `visible_*`)

## Progress / visible replay semantics

Ledger 现在会一起暴露：
- `signals.progress.intra_milestone_broadcast`：同里程碑持续播报合同
- `signals.visible.progress_last_replay_mode`
- `signals.visible.progress_last_replay_reason`
- `signals.visible.progress_last_replay_elapsed_seconds`
- `timeline.visible_progress.payload.replay_*`

这让读者能区分两类事实：
- **真实 milestone history**：子代理显式切换了阶段
- **visible replay**：阶段没切，但 heartbeat bridge 因静默超时又补播报了一次

## Lifecycle Semantics

- `queued` → no launch yet
- `launched` → launcher dispatched child but no progress history yet
- `in_progress` → progress history exists
- `completed` / authoritative surface state → closeout + runtime reconciliation reached stable end state

## Operational Rule

- **Writers** stay where they already are.
- **Readers** that need a single place to understand task truth should prefer the ledger.
- If a signal looks inconsistent, inspect the originating write surface first; the ledger is the projection, not the mutation surface.

## Refresh Points

The shared core refreshes the ledger from:
- `subagent_handoff_runner.py`
- `subagent_progress_runner.py`
- `subagent_closeout_runner.py`

So launch, milestone changes, same-milestone visible replay metadata, and final closeout all update the ledger automatically.
