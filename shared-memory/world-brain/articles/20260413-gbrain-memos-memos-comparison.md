---
type: article
slug: 20260413-gbrain-memos-memos-comparison
title: GBrain、MemOS 与 Memos 对比分析
status: active
updated: 2026-04-13
source_of_truth: world-brain
confidence: high
tags: [agent-memory, gbrain, memos, memos-project, openclaw, knowledge-system]
aliases: [GBrain 对比, MemOS 对比, Memos 对比]
---

## Executive Summary
这篇分析页收束了对 GBrain、MemOS（MemTensor/MemOS）与 Memos（usememos/memos）三类项目的结构级判断：GBrain 最强在知识运营协议，MemOS 最强在 Agent 记忆中间层抽象，Memos 最强在人类快速记录与浏览。对当前体系来说，最优路径不是直接替换现有 memory stack，而是先建立 `world-brain` 作为 canonical world knowledge source，再把 Memos 视作可选输入缓冲层、把 MemOS 视作未来可评估的检索/中间层候选。

## Compiled Truth
当前最关键的判断有四条：

1. **GBrain 不是单纯数据库项目，而是“知识底座 + 读写闭环 + 编译事实 + 维护纪律”的参考架构。** 它最值得借鉴的是 `Compiled Truth + Timeline` 双层页面模型、三层记忆分工（world / agent / session）、以及 dream/cron 驱动的维护纪律，而不是“10,000 个 markdown 文件”这种表面规模。

2. **MemOS 不是轻笔记产品，而是 Agent 记忆中间层/平台。** 它强调统一 Memory API、多模态记忆、MemCube、异步调度、反馈修正、OpenClaw Cloud/Local 插件。这说明它适合作为未来 retrieval / correction / multi-agent memory backend 的候选，但不应直接替代当前 markdown canonical source。

3. **Memos 不是 Agent Memory OS，而是人类输入与浏览层。** 它的优点在于 Markdown-native、时间线输入、快速捕捉、低维护、单二进制/轻部署。它适合做 quick capture / inbox / 人类笔记层，但不适合直接承担跨代理世界知识的真相源职责。

4. **对当前体系，正确路径是分层，而不是二选一。** 当前最优做法是：
   - `world-brain/` 承担 canonical world knowledge source
   - 现有 `MEMORY.md` / `Evolution-Rules.md` / `SESSION-STATE.md` 继续承担 agent memory / session
   - Memos 可作为未来的人类输入缓冲层
   - MemOS 可作为未来检索/中间层候选，而不是立即替换现有结构

## State
- 对象：GBrain / MemOS / Memos 三方结构比较
- 当前结论：先建结构规则层，再评估中间层替换
- 对当前系统的建议：先强化 `world-brain` 的 resolver + schema + 首批页面，再考虑 Memos/MemOS 接入
- 风险判断：若在结构规则未稳定前就引入重型 memory backend，只会加速混乱而不是提升记忆质量

## Open Threads
- 是否需要把 `world-brain` 后续接到某个检索层（现有 memory_search 之外）
- Memos 是否值得作为真正的人类 capture inbox 入口来接入
- MemOS 是否值得在未来做“小范围中间层 PoC”而非全盘切换

## See Also
- [compiled-truth-and-timeline](../concepts/compiled-truth-and-timeline.md)
- [world-brain-rollout](../projects/world-brain-rollout.md)

---

## Timeline
- 2026-04-13 | Source: 微信文章《YC CEO把自己第二大脑系统开源了：专供OpenClaw与Hermes，全息记忆打造迷你AGI》 + GitHub `garrytan/gbrain` README / skillpack | 确认 GBrain 的核心不是“迷你 AGI”叙事，而是知识运营结构：resolver、compiled truth、brain-agent loop、cron maintenance、brain vs memory vs session 三层分离。
- 2026-04-13 | Source: 微信文章《给 AI 装上大脑MemOS：开源 AI 记忆操作系统深度解读》 + GitHub `MemTensor/MemOS` README | 确认 MemOS 更偏 Agent memory middleware / platform：统一 Memory API、多模态、MemCube、scheduler、Cloud/Local OpenClaw 插件。
- 2026-04-13 | Source: GitHub `usememos/memos` README | 确认 Memos 的主定位是 self-hosted note-taking / quick capture / timeline-first UI，不应与 MemOS 混同为同类产品。
- 2026-04-13 | Source: 当前主会话结构化判断 | 已将最终结论收束为：Memos 更适合作为人类输入缓冲层，MemOS 更像未来中间层候选，当前 canonical world knowledge source 应先确定为 `world-brain/`。
