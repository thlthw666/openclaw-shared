---
type: project
slug: world-brain-rollout
title: World Brain 落地与接入项目
status: active
updated: 2026-04-13
source_of_truth: world-brain
confidence: high
tags: [world-brain, memory-architecture, rollout, openclaw]
aliases: [shared world-brain rollout, world-brain 接入]
---

## Executive Summary
`world-brain-rollout` 是当前体系中“世界知识层”正式落地的实施项目。它的目标不是替换现有 agent memory，而是在 `/root/.openclaw/shared-memory/world-brain/` 下建立一个跨代理共享、可审计、可持续扩展的 canonical world knowledge source，并把后续关于人、组织、项目、概念、文章的稳定知识逐步从杂散记忆中收束到统一结构里。

## Compiled Truth
该项目当前已经完成了**结构层落地**，进入**首批内容页铺设阶段**。

已完成：
1. 建立 `world-brain/` 目录结构
2. 编写 `README.md`
3. 编写 `RESOLVER.md`（主归档决策树）
4. 编写 `schema.md`（Compiled Truth + Timeline 页面骨架）
5. 为各子目录建立基础 README
6. 将“世界知识默认归档到 world-brain”写入 `AGENTS.md`

当前不做的事：
- 不把用户偏好、agent 规则、当前会话断点写进 world-brain
- 不把 MemOS 直接作为 canonical source
- 不把 Memos 直接当正式知识层

下一阶段重点：
- 建立首批高价值示范页
- 持续把稳定结构知识写入 world-brain
- 后续再评估是否需要检索层/中间层升级

## State
- 当前阶段：结构层已落地，内容层启动中
- 目标：建立跨代理共享的世界知识层
- 当前 canonical source：`/root/.openclaw/shared-memory/world-brain/`
- 已接入规则：新的人/组织/项目/概念/文章类稳定知识，默认优先进 world-brain

## Open Threads
- 是否需要下一步建立 `people/`、`orgs/` 的首批真实实体页
- 是否需要后续追加 `source-attribution` 与 `resolver-conflict` 概念页
- 是否需要未来接入独立检索层（在 markdown canonical source 稳定之后）

## See Also
- [compiled-truth-and-timeline](../concepts/compiled-truth-and-timeline.md)
- [20260413-gbrain-memos-memos-comparison](../articles/20260413-gbrain-memos-memos-comparison.md)

---

## Timeline
- 2026-04-13 | Source: 当前主会话设计决策 | 决定不再只讨论 memory 架构，而是正式建立 `/root/.openclaw/shared-memory/world-brain/` 作为世界知识层。
- 2026-04-13 | Source: 结构实现 | 已创建目录：`people/`、`orgs/`、`projects/`、`concepts/`、`articles/`、`daily/`、`sources/`、`inbox/`、`archive/`。
- 2026-04-13 | Source: 结构实现 | 已创建 `README.md`、`RESOLVER.md`、`schema.md`，并为各子目录补齐基础 README。
- 2026-04-13 | Source: workflow 规则更新 | 已把“世界知识默认归档到 world-brain”写入 `AGENTS.md`，后续不再把 world knowledge 与 agent memory 混存。
- 2026-04-13 | Source: 首批内容页实施 | 启动首批示范页建设：文章页《GBrain、MemOS 与 Memos 对比分析》、概念页《Compiled Truth + Timeline》、本项目页本身。
