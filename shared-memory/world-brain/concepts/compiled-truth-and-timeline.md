---
type: concept
slug: compiled-truth-and-timeline
title: Compiled Truth + Timeline
status: active
updated: 2026-04-13
source_of_truth: world-brain
confidence: high
tags: [knowledge-design, memory-architecture, world-brain, synthesis]
aliases: [双层页面模型, 编译事实与时间线]
---

## Executive Summary
`Compiled Truth + Timeline` 是一种双层知识页面模型：分隔线以上存放“当前最佳理解”，允许重写；分隔线以下存放“按时间追加的证据与变化”，只追加不回改。它解决了“只有流水账读不出现状”和“只有摘要缺乏证据链”这两个长期知识系统的核心矛盾。

## Compiled Truth
这个模型的核心价值不在“格式美观”，而在**认知压缩与证据保全同时成立**。

- **Compiled Truth**：负责回答“现在到底是什么情况”。它应该短、准、可重写，适合被 Agent 直接检索并用于回答。
- **Timeline**：负责回答“为什么会得出这个判断 / 它是怎么演变来的”。它必须只追加，不回改旧记录，保证可审计性。

当知识系统只有 Timeline 时，信息会越积越乱，最终变成日志堆；当知识系统只有摘要时，又会丢失证据与修正轨迹。双层模型的关键，是让“当前最佳理解”与“历史证据流”各司其职。

对当前体系，这个概念最适合成为 world-brain 页面默认结构。它既比单纯笔记更适合检索，也比黑盒向量摘要更适合长期校正。

## State
- 适用范围：人物页、组织页、项目页、概念页、文章页
- 当前角色：world-brain 的默认页面结构原则之一
- 直接收益：提高 30 秒读懂现状的能力，同时保留证据链
- 主要风险：如果 Compiled Truth 不回指 Timeline，会退化成不可审计的“漂亮幻觉”

## Open Threads
- 是否需要后续补一个 `source-attribution` 概念页，专门约束 Timeline 来源格式
- 是否需要给不同页面类型再定义更细粒度的 field 模板

## See Also
- [world-brain-rollout](../projects/world-brain-rollout.md)
- [20260413-gbrain-memos-memos-comparison](../articles/20260413-gbrain-memos-memos-comparison.md)

---

## Timeline
- 2026-04-13 | Source: GitHub `garrytan/gbrain` 文档 `compiled-truth.md` | 识别到 GBrain 的双层页面模型是其最值得迁移的结构原则之一：上层为当前综合判断，下层为只追加的历史证据流。
- 2026-04-13 | Source: 当前主会话结构化判断 | 已决定将 `Compiled Truth + Timeline` 作为 `world-brain/schema.md` 的默认页面骨架，而不是继续使用单层流水笔记模型。
