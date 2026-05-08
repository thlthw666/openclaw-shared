---
description: 从 queue/runtime 文件到实际执行前的预检桥接规则，防止坏任务直接落地执行。
---

# Queue -> Execution Bridge (Preflight)

## Purpose

Define the **minimum bridge contract** between a queue entry and an execution start decision.

This layer exists because:
- `frontdoor_write.py` can render / insert queue entries
- but queue insertion does **not** start execution by itself
- the system still needs an explicit dispatcher step to decide: continue in heartbeat, hand off to subagent, or do nothing

This bridge stays intentionally small.

It is **not**:
- a daemon
- a watcher
- a replacement for `HEARTBEAT.md`
- a replacement for `tasks/QUEUE.md`
- a replacement for real subagent spawning

## Non-daemon rule

Current scope is **explicit dispatch**, not background auto-consumption.

That means:
- a caller runs the bridge script intentionally
- the bridge script reads queue state
- the bridge script emits a dispatch decision
- only the `heartbeat` path is startable directly in the script itself
- the `subagent` path is emitted as a handoff packet and then consumed by a separate explicit thin launcher (`subagent_handoff_runner.py`)

## Input contract

A queue candidate is valid when all of the following are true:
- it lives under `Ready` or `In Progress`
- it is unchecked (`- [ ]`)
- it has a title
- it has a `Runtime:` field

Recognized queue metadata fields:
- `Goal`
- `Done`
- `Blocked`
- `Reply`
- `Runtime`
- `Delivery-Template`
- `Handoff`
- `Checkpoint`
- `Return-to-main`

## Dispatch decision contract

The bridge returns JSON with these stable fields:

- `ok`
- `bridge_version`
- `queue_path`
- `selected_title`
- `selected_section`
- `runtime`
- `dispatch_kind`
- `can_start_here`
- `reason`
- `task`
- `handoff_packet`
- `effects`

### `dispatch_kind`

Current values:
- `heartbeat_continue`
- `subagent_handoff`
- `cron_no_dispatch`
- `blocked_no_dispatch`
- `done_no_dispatch`
- `idle_no_dispatch`

### Meaning

#### `heartbeat_continue`
Use when runtime is `current-session`.

This is the only path the preflight bridge can start directly today.

If `--start heartbeat --write` is used:
- `Ready` -> `In Progress`
- a bridge state JSON file may be written
- `SESSION-STATE.md` may be refreshed with the selected task snapshot

#### `subagent_handoff`
Use when runtime is `subagent`.

Current scope:
- emit a structured handoff packet
- optionally persist bridge state
- do **not** pretend a worker has already been spawned

If a caller wants real execution, it must still launch a real subagent using the emitted handoff packet.

#### `cron_no_dispatch`
Use when runtime is `cron`.

The queue bridge does not turn itself into a cron scheduler.

#### `blocked_no_dispatch` / `done_no_dispatch` / `idle_no_dispatch`
No execution start should happen.

## Handoff packet contract

The bridge emits a minimal handoff packet shaped for either heartbeat continuation or subagent launch.

Fields:
- `title`
- `runtime`
- `agent_id`
- `parent_session_key_hint`
- `goal`
- `done`
- `blocked`
- `reply`
- `delivery_template`
- `handoff`
- `checkpoint`
- `return_to_main`
- `task_text`

This packet is intentionally small:
- enough to start execution or continue work
- not a replacement for planning files

## Side-effect boundaries

Allowed side effects in this preflight phase:
- move one queue item from `Ready` to `In Progress`
- write a bridge-state JSON file
- write / refresh a `SESSION-STATE.md` snapshot

Not allowed in this preflight phase:
- background watcher loops
- fake auto-consumption claims
- implicit subagent spawning without a real launcher
- queue rewrites unrelated to the selected item

## Recommended commands

Inspect only:
```bash
python3 skills/orchestration-frontdoor/scripts/queue_execution_bridge.py \
  --queue tasks/QUEUE.md
```

Inspect a specific task:
```bash
python3 skills/orchestration-frontdoor/scripts/queue_execution_bridge.py \
  --queue tasks/QUEUE.md \
  --title "@demo-agent: 方案 B 第二十五阶段（subagent launcher thin path / explicit handoff runner）"
```

Start the heartbeat path on a `current-session` task:
```bash
python3 skills/orchestration-frontdoor/scripts/queue_execution_bridge.py \
  --queue tasks/QUEUE.md \
  --title "某个 current-session 任务标题" \
  --start heartbeat \
  --write \
  --session-state SESSION-STATE.md \
  --bridge-state tasks/execution-bridge-state.json
```

Run executable bridge preflight regression:
```bash
python3 skills/orchestration-frontdoor/scripts/run_bridge_preflight.py
```

## Continuation after handoff

Execution bridge 只负责回答：**下一步怎么启动**。

如果 subagent 已经被启动过，但后续出现：
- queue 仍在 `In Progress`
- 当前 child run 已结束
- active subagents = 0
- 当前 milestone 仍未完成

则问题已经不再是 execution-start，而是 **continuation / supervisor gap**。

当前工作区的最小补丁是：
- `subagent_handoff_runner.py`：负责第一次真实 handoff
- `subagent_progress_runner.py`：负责里程碑播报
- `subagent_closeout_runner.py`：负责最终 queue 收口
- `subagent_orphan_supervisor.py`：负责检测 orphaned `In Progress` 并决定 `resume / no_op / blocked`

也就是说：
- `queue_execution_bridge.py` 解决“还没启动”
- `subagent_orphan_supervisor.py` 解决“启动过，但断在半路”

## Boundary summary

The bridge now answers one narrow question:

> A queue task exists. What is the next real execution start step?

It does not answer the larger question:

> How do we build a full autonomous worker system?

That bigger question remains intentionally out of scope for this phase.
