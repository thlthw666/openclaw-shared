---
description: available_skills 与磁盘技能目录的刷新生命周期和适用边界。
---

# Skill Catalog / `available_skills` Refresh

## Engineering Boundary

OpenClaw **does support** safe skill-catalog refresh for active sessions, but the boundary is fixed:

1. the gateway watcher bumps a global skills snapshot version when a watched `SKILL.md` changes
2. each session picks up that new snapshot on its **next turn**
3. the current in-flight turn does **not** hot-swap its prompt mid-response

所以 refresh 是 **safe + next-turn**，不是 **same-turn mutable**。

## Refresh contract

`run_skill_catalog_refresh.py` 现在显式输出：

```json
{
  "contract_version": "skill-catalog-refresh-contract-v1",
  "safe_refresh": true,
  "same_turn_hot_swap": false,
  "next_turn_activation": true,
  "stale_state": "stale_until_next_turn",
  "visible_state": "visible"
}
```

稳定解释：
- **same-turn 不生效**：当前这轮提示词不会半途热更新
- **next-turn 才生效**：下一次 benign turn（用户新消息 / heartbeat / 会话恢复）才会消费新的 `skillsSnapshot`
- **stale_until_next_turn 是安全态，不是坏态**：说明 adapter 已刷新，但 live session 还没吃到新 snapshot

## What the Watcher Actually Watches

当前 OpenClaw watcher 只看 `SKILL.md`（`add` / `change` / `unlink`）。

这意味着：
- 改 shared core Python 脚本，**如果 skill 名称/描述没变**，通常不需要 catalog refresh
- 新增 skill、删除 skill、修改 discoverability/description，**需要**刷新本地 adapter `SKILL.md`

## Shared-core lifecycle

对 `orchestration-frontdoor-shared` 而言：
- runtime behavior 在 shared core
- workspace agents 现在暴露两层 thin adapter：`skills/orchestration-frontdoor/`（兼容入口）与 `skills/long-task-skill/`（发现性入口）
- discoverability 取决于每个 workspace adapter 的 `SKILL.md`

所以稳定路径是：
1. reinstall / refresh workspace adapters
2. 确保每个 adapter `SKILL.md` 被改动（install 会做；`--touch-skill-md` 也会做）
3. 等 agent 的 **next turn**
4. 再验证 session snapshot 是否已经包含 `orchestration-frontdoor` 与 / 或 `long-task-skill`

## Tooling

使用：

```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/run_skill_catalog_refresh.py --force --touch-skill-md
```

helper 负责两件事：
- reinstall / touch workspace adapters
- 对每个 agent main session 给出显式 `session_snapshot.status`
- 同时输出 `refresh_contract` 与 `verification_runbook`

## Verification states

- `visible` — 当前 session snapshot 已经包含该 skill，可直接使用
- `stale_until_next_turn` — adapter 已刷新，但活跃 session 仍在沿用旧 snapshot；等下一轮再看
- `no_main_session` — 还没有 main-session snapshot 可检查；首次启动/恢复后再验证
- `adapter_missing` — 本地 adapter 还没装好，先修 adapter 再谈可见性

## Verification runbook

推荐执行顺序：

1. 运行 refresh helper：
   ```bash
   python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/run_skill_catalog_refresh.py --force --touch-skill-md
   ```
2. 看每个 workspace 的 `session_snapshot.status`
3. 如果是 `stale_until_next_turn`，稳定对外解释：
   > 刷新已经安全落地，但当前 live session 仍持有旧的 `available_skills` 快照；下一轮用户消息 / heartbeat / 会话恢复后才会生效。
4. 等下一次 benign turn 后，再次运行 helper；若状态转成 `visible`，说明 next-turn 生效已完成

## Smoke path

```bash
python3 /root/.openclaw/skills/orchestration-frontdoor-shared/scripts/run_skill_catalog_refresh_smoke.py
```

这条 smoke 会构造：
- 一个已经 `visible` 的 session snapshot
- 一个 `stale_until_next_turn` 的 session snapshot
- 一个 `no_main_session` 的场景

并验证 helper 输出的 contract / state / verification path 与边界一致。

## Operational advice

如果你需要让某个当前空闲会话尽快拿到新 skill，可以主动触发一个 benign next turn（例如下一条用户消息 / heartbeat）。

**不要**尝试在当前 response 中途篡改 prompt 或宣称 same-turn 已热更新。
