---
description: 哪些场景允许写 shared 文件、哪些必须留在 workspace 内的写入边界说明。
---

# Write Boundaries

This skill may help write to real files, but only through **controlled insertion**.

## Allowed target files
- `tasks/QUEUE.md`
- `tasks/RUNTIME_TASKS.md`

## Allowed QUEUE sections
- `Ready`
- `In Progress`
- `Blocked`
- `Done`

## Allowed RUNTIME_TASKS sections
- `Active Cron Rules`
- `Inactive / Legacy Cron Rules`
- `Archived Delivery Patterns`

## Non-goals
- arbitrary file edits
- replacing the full file
- deleting existing entries
- cross-file refactors

## Safety rule
If the requested target file or section is not in the allowlist, stop and return an error instead of guessing.
