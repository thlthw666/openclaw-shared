---
description: 显式子代理接力的最薄启动路径，定义 handoff 时如何起子代理与写状态。
---

# Subagent Handoff Launcher (Thin Path)

## Purpose

Turn a `subagent_handoff` packet into **one explicit real launch step**.

This layer exists so the system can now do:

`queue task -> queue_execution_bridge.py -> handoff packet -> subagent_handoff_runner.py -> real child session`

without pretending a watcher / daemon already exists.

## Boundary

This runner is intentionally thin.

It **does**:
- consume a handoff packet (direct file or queue entry)
- resolve a parent session
- send a real `/subagents spawn ...` command through `openclaw gateway call chat.send`
- optionally wait a few seconds to confirm a new child session becomes visible
- optionally move one queue task from `Ready` to `In Progress`
- optionally write `SESSION-STATE.md` and a launcher-state JSON
- when write-path is enabled, derive a stable launcher-state path by default
- inject a progress contract into the child handoff so milestone switches can be written back explicitly
- inject a closeout contract into the child handoff so the task knows how to settle itself when done

It **does not**:
- keep watching the child forever
- retry forever
- act as a queue daemon
- replace `HEARTBEAT.md`
- claim a supervisor loop exists

## Why `chat.send`

`chat.send` is currently the cleanest thin launcher path because it:
- targets a real existing session directly (`sessionKey`)
- returns immediately with `status=started`
- lets the session itself consume the built-in `/subagents spawn ...` command
- reuses the existing `sessions_spawn` / subagent runtime instead of inventing a fake wrapper

So the launcher stays a wrapper around **real existing runtime capability**, not a parallel engine.

## Contract inputs

The runner accepts either:

### A. Direct packet
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_handoff_runner.py \
  --packet /tmp/handoff.json
```

### B. Queue task
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_handoff_runner.py \
  --queue tasks/QUEUE.md \
  --title "@demo-agent: 方案 B 第二十五阶段（subagent launcher thin path / explicit handoff runner）"
```

When loading from queue, the runner reuses the bridge semantics and requires:
- `dispatch_kind=subagent_handoff`
- a real handoff packet

## Launch command

Dry-run only:
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_handoff_runner.py \
  --queue tasks/QUEUE.md \
  --title "某个 subagent 任务标题"
```

Real launch:
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_handoff_runner.py \
  --queue tasks/QUEUE.md \
  --title "某个 subagent 任务标题" \
  --launch \
  --write \
  --session-state SESSION-STATE.md \
  --launcher-state tasks/subagent-launcher-state.json
```

## Output contract

Stable result fields:
- `ok`
- `launcher_version`
- `source`
- `selected_title`
- `queue_path`
- `runtime`
- `agent_id`
- `parent_session_key`
- `parent_session_id`
- `launch_method`
- `launch_requested`
- `deliver`
- `handoff_packet`
- `launcher_state_path`
- `progress`
- `closeout`
- `spawn_message_preview`
- `send_result`
- `child_session_key`
- `child_session_id`
- `child_visible`
- `effects`

## Smoke path

Real launch smoke validation command:
```bash
python3 skills/orchestration-frontdoor/scripts/run_subagent_launcher_smoke.py
```

Meaning:
- use a fixture queue task
- emit a real handoff packet
- call the thin launcher with `--launch`
- confirm `chat.send` returns `status=started`
- confirm a new child session becomes visible
- confirm the queue task moves `Ready -> In Progress`

Result settlement smoke validation command:
```bash
python3 skills/orchestration-frontdoor/scripts/run_subagent_closeout_smoke.py
```

Meaning:
- use a fixture `In Progress` subagent task
- inject a fake child session result log
- run the explicit closeout runner
- confirm the queue task moves `In Progress -> Done`
- confirm launcher-state / closeout-state are both written

## Honest claim boundary

After this phase, the truthful claim is:

> `subagent_handoff` is now consumable by an explicit thin launcher.

The truthful claim is **not**:

> the system now has a queue watcher / autonomous supervisor.

That stronger statement would require more than a one-shot runner and remains out of scope.
