# Dream Cycle（梦境循环）

> GBrain 最有想象力的功能：Agent 在用户睡觉时自动执行——扫描当天对话、检测新人、修复引用、整合碎片。用户醒来，大脑已经变聪明了。

## State
- **类型:** 自动化管道 / 记忆复合机制
- **来源:** GBrain Skillpack - cron-schedule.md
- **执行时间:** 每日凌晨 2:00（用户睡觉时）
- **运行平台:** OpenClaw DREAMS.md / cron jobs

## What It Is
Dream Cycle 是 GBrain 的自动化记忆复合管道：每日凌晨执行，扫描当天对话中的新实体、更新 Timeline、修复引用、从新条目重新生成 Compiled Truth。没有它，知识会慢慢腐烂；有它，睡着也在变聪明。

## 四个 Phase

**Phase 1: 实体扫描（Entity Sweep）**
- 扫描当天所有对话
- 检测新出现的人名、公司名、想法
- 无页面 → 创建 + 补全信息
- 页面太薄（<5 行 compiled truth）→ 自动 enrichment

**Phase 2: 引用修复（Citation Fix）**
- 找到断裂的交叉引用
- 修复或标记

**Phase 3: 记忆整合（Memory Consolidation）**
- 碎片信息合并到对应页面
- 从 Timeline 的新条目重新生成 Compiled Truth
- 对旧认知的修正反映在"当前最准确认知"中

**Phase 4: 同步**
- gbrain sync --no-pull --no-embed
- gbrain embed --stale

## 为什么是 killer feature
大多数记忆系统的问题是：知识只进不出。Dream Cycle 让知识在睡眠中复合——碎片被整合，引用被修复，Compiled Truth 被更新。

没有 Dream Cycle，知识会慢慢腐烂：有新页，没维护。有 Dream Cycle，知识会自然生长：睡着也在变聪明。

## OpenClaw 现状
我们有 DREAMS.md 梦境系统，做梦境摘要。但没有做到：
- 实体级别的自动补全
- 引用修复
- 从 Timeline 重新生成 Compiled Truth

## See Also
- [[gbrain]]
- [[entity-detection]]

---

## Timeline
- **2026-04-13** | tech-explorer-agent 深度理解 Dream Cycle 的四个阶段 [来源: GBrain cron-schedule.md]
