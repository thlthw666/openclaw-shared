---
description: Lightweight frontdoor for file-based orchestration across agent workspaces.
  Alias this as the long-task skill when a user says “调用长任务技能”, “长任务技能”, “继续这个长任务”,
  or asks for queue-first reminder/report/inspection/long-form delivery routing into
  current-session, subagent, or cron.
metadata: {}
name: orchestration-frontdoor
---



# Orchestration Frontdoor

This workspace adapter keeps the familiar `skills/orchestration-frontdoor/...` entrypoints while delegating the real logic to the shared core at `/root/.openclaw/skills/orchestration-frontdoor-shared`.


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## Use This Adapter For

- triggering the compatibility-facing `orchestration-frontdoor` skill inside this workspace
- matching user intent that naturally says “长任务技能” / “调用长任务技能” even when historical prompts still point at the old internal name
- running existing workspace-relative commands such as:
  - `python3 skills/orchestration-frontdoor/scripts/frontdoor_write.py ...`
  - `python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py ...`
  - `python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py ...`
- keeping old task prompts, queue items, and session notes non-breaking after shared extraction

## Shared vs Local Boundary

Shared core owns:
- task classification / runtime selection logic
- queue/runtime write helpers
- subagent handoff / progress / closeout helpers
- regression fixtures, examples, and shared references
- the trigger mapping contract that makes “长任务技能” a stable discoverability phrase

This workspace adapter owns:
- the trigger surface (`skills/orchestration-frontdoor/`)
- workspace-relative script paths for compatibility
- optional local profile JSON mirrors under `profiles/`
- workspace data files such as `tasks/`, `SESSION-STATE.md`, `memory/`

## Trigger Mapping

Treat this adapter as the compatibility twin of the user-facing `long-task-skill` entry.
Trigger phrases that should route here include:
- “调用长任务技能”
- “长任务技能”
- “继续这个长任务” / “继续推进长任务”
- long-running delivery / queue-first orchestration requests that need reminder / report / inspection / long-form routing

## Shared Core Files

Read the shared core when you need the full workflow or reference docs:
- core skill: `/root/.openclaw/skills/orchestration-frontdoor-shared/SKILL.md`
- shared boundary: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/shared-boundary.md`
- trigger mapping: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/trigger-mapping.md`
- task classes: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/task-classes.md`
- runtime choice: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/runtime-selection.md`
- file mapping: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/file-mapping.md`
- write boundaries: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/write-boundaries.md`
- task ledger read model: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/task-ledger.md`
- mixed-source reply contract: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/reply-contract.md`
- catalog refresh lifecycle: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/skill-catalog-refresh.md`
- execution bridge: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/execution-bridge.md`
- subagent launcher: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/subagent-launcher.md`
- subagent progress: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/subagent-progress.md`
- subagent closeout: `/root/.openclaw/skills/orchestration-frontdoor-shared/references/subagent-closeout.md`

## Adapter Rule

Prefer the local wrapper scripts when an existing workspace prompt or automation already references `skills/orchestration-frontdoor/scripts/...`.
Use the shared core as the source-of-truth when editing behavior, references, fixtures, tests, or trigger/discoverability mapping.


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.