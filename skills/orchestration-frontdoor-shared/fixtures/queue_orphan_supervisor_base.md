# Task Queue

## Ready

## In Progress

- [ ] @demo-agent: 桥接夹具（orphan supervisor smoke path）
  - Goal: Detect an orphaned in-progress subagent task and decide resume / no-op / blocked from queue + launcher + progress + registry state.
  - Done: supervisor emits stable decision JSON and can safely mock-resume the orphaned task.
  - Blocked: Only when queue / launcher / progress / registry state cannot be read reliably, or resume would repeat an uncontrolled external side effect.
  - Reply: Return the supervisor decision, why it chose it, and whether resume was triggered.
  - Runtime: subagent
  - Handoff: Reuse the existing handoff packet; do not rebuild the whole task from scratch.
  - Checkpoint: Cover active=>no-op, orphaned=>resume, and missing-progress=>blocked.
  - Return-to-main: Report whether orphan detection and safe resume both worked.

## Blocked

## Done
