# Task Queue

> Fixture for explicit subagent closeout validation.

## Ready

## In Progress

- [ ] @demo-agent: 桥接夹具（closeout smoke path）
  - Goal: Reply only with exactly `closeout smoke ok`.
  - Done: final child result is available, queue closes into Done automatically, and launcher/closeout state files are written.
  - Blocked: if the closeout runner cannot recover the final child result and settle queue state honestly.
  - Reply: closeout smoke ok
  - Runtime: subagent
  - Handoff: 这是 explicit closeout smoke path；只验证 final child result -> queue closeout -> state writeback。
  - Checkpoint: child result available -> queue Done
  - Return-to-main: closeout smoke ok

## Blocked

## Done
