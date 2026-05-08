---
description: 根据任务类型、时效、复杂度与风险选择合适运行时的规则。
---

# Runtime Selection

## current-session
Choose when:
- expected time is short
- the task can finish in 1-3 actions
- the result can be returned directly now
- the work does not need to continue after this reply boundary

Do **not** choose `current-session` when the real expectation is: "write it to queue now, then keep advancing automatically without another user turn". In that case, `subagent` is usually the correct runtime.

## subagent
Choose when:
- expected time > 30 seconds
- steps are many or likely to span turns
- there is a clear handoff/checkpoint/return-to-main shape
- the task is long-form delivery, code work, batch processing, or long research

## cron
Choose when:
- timing matters
- the task is periodic or scheduled
- it should run independently of the current chat turn
- normal operation should stay quiet

## Priority Rule
If a user explicitly specifies the runtime, respect it unless it breaks safety or the task definition.

If runtime is `auto`, choose in this order:
1. cron for true periodic scheduled tasks
2. subagent for long multi-step tasks
3. current-session for quick direct tasks
