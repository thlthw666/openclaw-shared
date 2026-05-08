---
description: '用在公文类与正式材料写作，包括通知、请示、报告、汇报、总结、方案、发言稿、讲话稿、通报、纪要等。负责根据文种与场景，把已写透的主旨整理成规范、稳妥、层级清晰的正式文本。


  触发场景：用户明确请求此功能时


  关键词：official、document、writing'
metadata: {}
name: official-document-writing
---



# official-document-writing


## 输出格式

返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 参考文档索引

| 文档 | 描述 |
|------|------|
| [定位](references/定位.md) | [待润色] 定位的详细说明 |
| [先读这些 references](references/先读这些-references.md) | [待润色] 先读这些 references的详细说明 |
| [固定链路](references/固定链路.md) | [待润色] 固定链路的详细说明 |
| [工作顺序](references/工作顺序.md) | [待润色] 工作顺序的详细说明 |
| [第一版优先支持的高频文种](references/第一版优先支持的高频文种.md) | [待润色] 第一版优先支持的高频文种的详细说明 |
| [最低输出要求](references/最低输出要求.md) | [待润色] 最低输出要求的详细说明 |
| [额外硬要求（本轮新增）](references/额外硬要求本轮新增.md) | [待润色] 额外硬要求（本轮新增）的详细说明 |
| [Stop Hook](references/Stop-Hook.md) | [待润色] Stop Hook的详细说明 |
| [参考说明](references/参考说明.md) | [待润色] 参考说明的详细说明 |
| [边界](references/边界.md) | [待润色] 边界的详细说明 |
| [通用错误案例](references/common-errors.md) | 公文写作常见错误与规避 |
| [文种类型说明](references/document-types.md) | 15种公文体裁分类与选用 |
| [通知要素](references/notice-required-slots.md) | 通知类文本必备要素清单 |
| [输出协议](references/output-protocol.md) | 正式材料输出规范 |
| [政策红线](references/policy-boundaries.md) | 政策边界与合规要求 |
| [审核清单](references/review-checklist.md) | 发稿前审核项 |
| [结构模板总览](references/structure-templates.md) | 各文种结构模板索引 |
| [论点模式](references/theory-article-argument-patterns.md) | 论说文论点展开模式 |
| [语气风格](references/tone-and-register.md) | 正式文体语气规范 |
| [老笔头核心原则](references/laobitou-core-principles.md) | 资深公文好手的核心原则 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。








---

## 延伸阅读：Wiki 知识库

本技能配备了持续进化的知识库，详见 [wiki/index.md](wiki/index.md)。

**核心内容**：
- [Concepts](wiki/compiled/concepts/): 32 条
- [Patterns](wiki/compiled/patterns/): 31 条
- [Anti-Patterns](wiki/compiled/anti-patterns/): 21 条
- [Best-Practices](wiki/compiled/best-practices/): 36 条

## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.