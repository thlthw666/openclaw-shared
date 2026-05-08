---
description: Use when building or operating an agent memory system that must unify
  identity, behavior rules, growth records, and user observations into one maintainable
  structure.
metadata: {}
name: agent-evolution-ledger
---



# agent-evolution-ledger

代理进化账本：管理身份、规则、观察与成长的核心枢纽。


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


## 参考文档索引

| 文档 | 描述 | 何时读取 |
|------|------|----------|
| [核心支柱](references/四个核心文件.md) | 账本的四个核心组成部分及职责。 | 规划记忆结构时。 |
| [进化机制](references/自动进化机制.md) | 如何实现代理的自我修正与升级。 | 用户给出反馈或发现错误时。 |
| [读取策略](references/系统读取策略关键.md) | 上下文管理中的优先级排序。 | 代理启动或任务开始前。 |
| [维护原则](references/维护原则.md) | 记忆生命周期管理标准。 | 执行 Dream 或整理任务时。 |
| [集成指南](references/嵌入现有工作流不另起系统.md) | 融入日常任务的轻量化路径。 | 优化执行流程时。 |
| [使用场景](references/何时使用这个技能.md) | 明确该技能的适用边界与触发条件。 | 判断是否启用该技能时。 |
| [反模式](references/不要这样做.md) | 常见误用场景与规避方法。 | 设计记忆架构时。 |
| [职责映射](references/与现有技能的职责映射.md) | 与其他技能的边界划分。 | 多技能协作时。 |
| [成长约定](references/共同成长约定.md) | 代理与用户的长期协作契约。 | 建立长期关系时。 |
| [晋升条件](references/晋升条件.md) | 技能从试验态到稳定态的标准。 | 评估技能成熟度时。 |
| [自动摘要](references/自动摘要更新.md) | 记忆自动压缩与升级机制。 | 执行 Dream 或整理任务时。 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.