---
description: 子代理里程碑进度桥，用于把执行中阶段性进展写回可见状态面。
---

# Subagent Milestone Progress Runner

## Purpose

把子任务的“阶段切换 + 同里程碑长时间静默补播报”收束成显式、可回写、可回归的状态链。

路径：

`launcher-state -> progress runner -> launcher-state.progress + progress-state + SESSION-STATE -> heartbeat bridge (stale replay only)`

这一步解决的问题不是“任务最终怎么结案”，而是：
- 子任务还没结束
- 主会话需要知道它当前推进到哪个里程碑
- 如果长时间停留在同一里程碑，也不能完全静默
- 且这些状态要能稳定落盘，而不是只存在于聊天文本里

## Boundary

它 **会**：
- 读取 launcher-state 中的 `selected_title / queue_path / handoff_packet`
- 记录显式 milestone event（`milestone / status / note / updated_at`）
- 把当前 milestone 回写进 `launcher-state.progress`
- 额外写一份 `progress-state.json`
- 按需刷新 `SESSION-STATE.md`，让当前断点与下一步对齐最新 milestone
- 对完全相同的连续 progress 更新做 no-op，避免无意义重复追加
- 在 `launcher-state.progress.intra_milestone_broadcast` 中保留“同里程碑持续播报”合同
- 由 `subagent_heartbeat_bridge.py` 在 **同一 milestone 已播报过、child 仍活跃、且静默超过 `stale_after_seconds`** 时，补发一条可见 progress 同步
- 补播报只更新 `visible_broadcast.progress`，**不会**伪造新 milestone history
- 在 `visible bridge auto + deliver=true` 时，继续保留主 session assistant note，同时按 `reply_contract.latest_external_event` 尝试做一跳外发；当前最小实现已支持 Feishu DM 的 bot/open_id/message_id 定位与主动送达

它 **不会**：
- 充当 watcher / daemon
- 自动猜测什么时候切换里程碑
- 代替最终 closeout
- 把 heartbeat stale replay 伪装成新的 milestone event
- 假装系统已经有 supervisor loop

## Recommended command

Dry-run：
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py \
  --launcher-state tasks/subagent-launcher-state-bdpan-improve.json \
  --milestone "P2：里程碑进度自动播报已实现并通过 smoke" \
  --status milestone_reached \
  --note "progress-state / launcher-state.progress / SESSION-STATE 已完成回写"
```

真实写入：
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py \
  --launcher-state tasks/subagent-launcher-state-bdpan-improve.json \
  --milestone "P2：里程碑进度自动播报已实现并通过 smoke" \
  --status milestone_reached \
  --note "progress-state / launcher-state.progress / SESSION-STATE 已完成回写" \
  --session-state SESSION-STATE.md \
  --write
```

## Same-milestone continuous progress contract

默认合同写在 `launcher-state.progress.intra_milestone_broadcast`：

```json
{
  "policy_version": "subagent-intra-milestone-progress-v1",
  "enabled": true,
  "replay_via": "heartbeat_bridge",
  "stale_after_seconds": 900,
  "allowed_statuses": ["in_progress"],
  "history_mutation": "none"
}
```

含义：
- 子代理仍然只在**阶段切换**时调用 `subagent_progress_runner.py`
- 若阶段没切、任务仍活跃、heartbeat 触发且静默超时，bridge 可以补发一条“当前仍在这个阶段”的同步
- 这条补发属于 **visible replay**，不是新的 progress history

## Smoke path

```bash
python3 skills/orchestration-frontdoor/scripts/run_subagent_progress_smoke.py
python3 skills/orchestration-frontdoor/scripts/run_subagent_intra_milestone_progress_smoke.py
```

Meaning:
- 第一条 smoke：验证 milestone one -> milestone two 的显式 progress 回写，以及 closeout 仍能正常 `In Progress -> Done`
- 第二条 smoke：验证 heartbeat bridge 能在同一 milestone 长时间静默后补发进展，且不会污染 history

## Honest claim boundary

现在可以诚实地说：

> 子任务的里程碑切换已经有一条显式、可回写、可重跑、可回归的 progress path；如果任务长时间停留在同一里程碑，heartbeat bridge 也能按静默阈值继续补发当前阶段的进展同步，而不伪造新的里程碑事件。

但还不能说：

> 系统已经会自动监控所有后台任务并自己发现每个阶段切换。

后者仍然属于 watcher / supervisor 范围，超出当前 phase scope。
