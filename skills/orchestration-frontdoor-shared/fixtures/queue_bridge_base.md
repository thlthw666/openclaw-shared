# Task Queue

> Fixture for queue -> execution bridge preflight.

## Ready

- [ ] @demo-agent: 桥接夹具（heartbeat path）
  - Goal: 证明 current-session 任务可从 Ready 被显式桥接到 In Progress，并写出 SESSION-STATE / bridge-state。
  - Done: 队列位置更新，且 session-state / bridge-state 文件已生成。
  - Blocked: 若桥接脚本不能安全改写单条 queue 状态，则本夹具失败。
  - Reply: 完成后返回 bridge 输出。
  - Runtime: current-session
  - Handoff: 由 queue bridge 显式 claim，不依赖 watcher。
  - Checkpoint: Ready -> In Progress
  - Return-to-main: 回报 heartbeat bridge 已真实可执行。

## In Progress

- [ ] @demo-agent: 桥接夹具（subagent path）
  - Goal: 证明 subagent runtime 会被桥接脚本识别成 handoff packet，而不是假装已经有后台 worker。
  - Done: 输出结构化 handoff_packet，且 dispatch_kind=subagent_handoff。
  - Blocked: 若脚本把 subagent 误判成可直接在本地启动，则夹具失败。
  - Reply: 返回 handoff packet 预览。
  - Runtime: subagent
  - Handoff: 这里只做显式 handoff 预检，不假装已 spawn。
  - Checkpoint: emit handoff packet only
  - Return-to-main: 说明 subagent 仍需要真实 launcher。

## Blocked

## Done
