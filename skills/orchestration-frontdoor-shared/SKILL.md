---
description: Shared core for the cross-workspace orchestration-frontdoor long-task
  skill. Use when maintaining, validating, or installing the shared file-based orchestration
  frontdoor that powers workspace adapters for reminder/report/inspection/long-form
  delivery routing, queue/runtime writes, and subagent handoff/progress/closeout flows.
metadata: {}
name: orchestration-frontdoor-shared
---



# Orchestration Frontdoor Shared Core

This is the shared source-of-truth behind workspace-local `orchestration-frontdoor` compatibility adapters and the user-facing `long-task-skill` discoverability adapters.

Keep **shared / global** material here:
- task classification
- runtime selection
- task block rendering
- queue/runtime controlled writes
- subagent handoff / visible progress / closeout helpers
- regression fixtures, examples, and core references

Keep **workspace-local** material outside this core:
- the trigger surfaces at `skills/orchestration-frontdoor/` and `skills/long-task-skill/`
- workspace-relative compatibility wrappers under `skills/orchestration-frontdoor/scripts/` and `skills/long-task-skill/scripts/`
- workspace data files such as `tasks/`, `SESSION-STATE.md`, `memory/`, `HEARTBEAT.md`
- agent-specific examples, naming habits, and delivery conventions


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


## Install / Refresh Workspace Adapters

Create fresh adapters with:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/install_workspace_adapter.py \
  /root/.openclaw/workspace-general-agent \
  /root/.openclaw/workspace-cognitive-agent \
  /root/.openclaw/workspace-stock-analyst-agent \
  /root/.openclaw/workspace-tech-explorer-agent \
  /root/.openclaw/workspace-trend-agent \
  /root/.openclaw/workspace-writer-agent \
  --force
```

Pin / verify an existing workspace against the shared contract with:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent --write
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/sync_workspace_adapter_contract.py \
  /root/.openclaw/workspace-stock-analyst-agent
```

Behavior:
- keeps all real logic in this shared core
- keeps workspace entrypoints non-breaking via thin wrappers
- copies shared profile JSON mirrors into each adapter, including the pinned `shared-core-governance.json`
- gives you an explicit drift check instead of relying on manual shared/workspace sync

Catalog visibility / `available_skills` refresh:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/run_skill_catalog_refresh.py --force --touch-skill-md
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/run_skill_catalog_refresh_smoke.py
```
This uses the safe OpenClaw path: refresh adapter `SKILL.md` now, never claim same-turn hot-swap, then let each active session pick up the new catalog on its **next turn**.

## References

Read only what you need:
- shared vs local boundary -> `references/shared-boundary.md`
- shared-core version / sync / drift governance -> `references/shared-governance.md`
- trigger mapping / discoverability -> `references/trigger-mapping.md`
- task classes -> `references/task-classes.md`
- runtime choice -> `references/runtime-selection.md`
- file destination mapping -> `references/file-mapping.md`
- controlled write boundaries -> `references/write-boundaries.md`
- result contract -> `references/result-contract.md`
- task ledger read model -> `references/task-ledger.md`
- mixed-source reply contract -> `references/reply-contract.md`
- shared release / rollback contract -> `references/shared-release.md`
- skill catalog refresh lifecycle -> `references/skill-catalog-refresh.md`
- profile semantics -> `references/profile-schema.md`
- queue -> execution bridge preflight -> `references/execution-bridge.md`
- explicit subagent handoff runner -> `references/subagent-launcher.md`
- visible progress bridge -> `references/subagent-progress.md`
- subagent result closeout -> `references/subagent-closeout.md`

## Shared Script Surface

For direct core use, call scripts from this directory:
```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/frontdoor_write.py --input /tmp/task.json --write
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/subagent_progress_runner.py --launcher-state tasks/subagent-launcher-state.json --milestone "阶段" --note "说明" --write
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/subagent_closeout_runner.py --launcher-state tasks/subagent-launcher-state.json --write
```

If an existing prompt / queue item / automation already points at `skills/orchestration-frontdoor/scripts/...`, keep using the workspace adapter path instead of rewriting historical commands.

## Boundary Rule

This shared core is a **frontdoor**, not an engine replacement.

Do not move workspace runtime state into the shared core. The shared layer should hold reusable orchestration behavior, while each agent workspace keeps its own queue, runtime tasks, session state, memory, and delivery context.

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.

### User Preferences
- 长任务在模型 fallback 失稳时，优先 current-session + local continuation，不强依赖显式 handoff 可见性。

### Known Fixes & Workarounds
- 当 fallback 模型仅能回字但不能承接长上下文时，应切换为降载/分段推进，而不是继续把完整大块输入硬塞进去。

### Custom Instruction Injection

面对长任务代理的模型链故障，frontdoor 应优先保障 continuity，再考虑恢复标准 handoff 主链路。