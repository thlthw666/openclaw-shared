# Entity Detection

> GBrain Skillpack 中最核心的操作纪律：每个消息进来，都异步 spawn 一个子代理扫描其中的实体（人名、公司名、概念、原创想法），然后自动写进对应的 brain 页面。

## State
- **类型:** 操作纪律 / Enrichment 管道的第一步
- **来源:** GBrain Skillpack - entity-detection.md
- **执行时机:** 每个 inbound message（异步，不阻塞主对话）
- **使用模型:** Sonnet 级别（便宜、快速，够用）

## What It Is
Entity Detection 是 GBrain 的核心操作纪律：每个 inbound 消息异步 spawn 一个子代理扫描其中的实体（人名/公司/概念/原创想法），自动写入对应 brain 页面并建立双向引用。执行时机是每个消息到达时，异步执行不阻塞主对话。

## The Loop（完整流程）
```
Signal arrives（消息进来）
  → DETECT: spawn 异步子代理扫描实体
  → READ: 先查 brain（gbrain search）
  → RESPOND: 带 brain 上下文回复
  → WRITE: 新信息写入 brain 页面
  → SYNC: gbrain sync 同步索引
```

## Detection Prompt 的关键设计
子代理被赋予的 prompt 包含三个步骤：
1. **原创想法优先**：用户表达的原话比改写更有价值，"原话 IS 洞察"
2. **实体提取**：人名/公司名/概念名 → 查重 → 追加时间线 or 建新页面
3. **反向链接（强制）**：每次提到一个实体，必须在那个实体页也加上指向当前来源的反向链接

## 为什么是异步
Entity Detection 如果同步执行，用户会等待 2 分钟。异步执行 = 用户立刻看到回复，子代理在后台悄悄建档案。

## 为什么用 Sonnet 不用 Opus
Entity Detection 是模式识别，不是深度推理。Sonnet 比 Opus 便宜 5-10 倍，速度够用。

## Back-Link 的铁律
每次提到一个实体，必须同时：
1. 更新实体页面的 Timeline
2. 在实体页面上加一条反向链接指向当前来源

没有反向链接 = 图是断的。"展示所有与这个人相关的信息"这个查询就跑不通。

## OpenClaw 现状
我们目前没有这个机制。每次对话的实体（人/公司/概念）没有被系统性地写进持久档案。下一步要把这个管道接进来。

## See Also
- [[gbrain]]
- [[dream-cycle]]

---

## Timeline
- **2026-04-13** | tech-explorer-agent 首次理解 Entity Detection 的完整设计 [来源: GBrain Skillpack 文档]
