---
description: shared core 使用的 profile JSON 字段语义与结构约定。
---

# Profile Schema（草案）

## 目的
把 `orchestration-frontdoor` 当前写死在代码里的仓库约定，先显式整理成一个最小 profile 结构。

**注意：**
这份 schema 当前仍是**配置草案**。

但语义边界已经更清楚：
- `current-workspace` 可以通过非破坏性的 `--profile` 路径进入显式回归
- `generic-draft` 目前仍只用于只读 preflight，不应直接接入真实写入链路

---

## 最小字段

```json
{
  "profile_name": "current-workspace",
  "target_files": {
    "queue": "tasks/QUEUE.md",
    "runtime": "tasks/RUNTIME_TASKS.md"
  },
  "sections": {
    "queue": ["Ready", "In Progress", "Blocked", "Done"],
    "runtime": [
      "Active Cron Rules",
      "Inactive / Legacy Cron Rules",
      "Archived Delivery Patterns"
    ]
  },
  "section_names": {
    "queue": {
      "ready": "Ready",
      "in_progress": "In Progress",
      "blocked": "Blocked",
      "done": "Done"
    },
    "runtime": {
      "active": "Active Cron Rules",
      "inactive": "Inactive / Legacy Cron Rules",
      "archived": "Archived Delivery Patterns"
    }
  },
  "status_to_section": {
    "queue": {
      "in_progress": ["in_progress", "in-progress", "working", "active"],
      "blocked": ["blocked"],
      "done": ["done", "complete", "completed"],
      "default": "Ready"
    },
    "runtime": {
      "inactive": ["inactive", "legacy"],
      "archived": ["archived", "archived-example", "archive"],
      "default": "Active Cron Rules"
    }
  },
  "mapping_rules": {
    "runtime_equals_cron": "runtime",
    "inspection_or_reminder_with_subagent": "runtime",
    "default_target": "queue"
  },
  "normalization": {
    "workspace_placeholder": "<workspace>",
    "normalize_workspace_targets": true
  }
}
```

---

## 字段说明

### `target_files`
定义 queue/runtime 两类目标文件路径。

### `sections`
定义允许写入的 section allowlist。

### `section_names`
把语义键（如 `in_progress` / `archived`）映射成真正 section 名。

### `status_to_section`
把 payload 里的状态词映射成 section 语义。

### `mapping_rules`
表达 frontdoor 的目标文件路由规则。

### `normalization`
定义 examples / contract 对 target path 的去噪策略。

---

## 非目标

这份 profile **不负责**：
- heartbeat 行为
- memory 行为
- queue 内容本身
- runtime 任务内容本身
- 对当前仓库底盘做自动重构

---

## 当前建议

先维持两套 profile 概念：
1. `current-workspace`：完整复刻当前仓库行为
2. `generic-draft`：只表达可共享最小骨架

先验证 profile 结构稳定，再决定是否真的让代码消费它。
