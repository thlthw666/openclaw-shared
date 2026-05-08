---
description: 任务产物、队列文件、运行态文件与交付文件的目标位置映射。
---

# File Mapping

## tasks/QUEUE.md
Use when the task is about **what should be actively advanced next**.

Good fit:
- current project phase
- current active implementation task
- blocked work that needs decision/recovery

## tasks/RUNTIME_TASKS.md
Use when the task is a **live rule or runtime entry**.

Good fit:
- active cron rules
- inactive legacy rules worth keeping as patterns
- archived delivery patterns

## Both Files
A task may appear in both places when:
- it is currently being built or modified (`QUEUE.md`)
- and it also has a durable runtime identity (`RUNTIME_TASKS.md`)

## Rule of Thumb
- `QUEUE.md` answers: what am I pushing now?
- `RUNTIME_TASKS.md` answers: what lives here over time?
