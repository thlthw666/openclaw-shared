# Task Queue

> Fixture for explicit subagent handoff launcher smoke validation.

## Ready

- [ ] @demo-agent: 桥接夹具（launcher smoke path）
  - Goal: Reply only with exactly `launcher smoke ok`.
  - Done: handoff packet can be consumed by the thin launcher, a child session becomes visible, and the child result is `launcher smoke ok`.
  - Blocked: if the runner cannot hand the packet into a real subagent runtime without pretending a watcher exists.
  - Reply: launcher smoke ok
  - Runtime: subagent
  - Handoff: 这是 explicit launcher smoke path；只验证 handoff packet -> runner -> subagent，可见即可，不引入 watcher/daemon。
  - Checkpoint: handoff packet -> chat.send -> subagent visible
  - Return-to-main: launcher smoke ok

## In Progress

## Blocked

## Done
