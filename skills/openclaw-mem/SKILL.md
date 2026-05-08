---
description: Session-first memory curator for OpenClaw. Keeps RAM clean, recall precise,
  and durable knowledge safe.
metadata: {}
name: openclaw-mem
---



# openclaw-mem

保持会话整洁，确保长期知识精准召回的系统。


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
| [TLDR](references/TLDR-for-humans.md) | 快速入门手册。 | 首次使用或快速复核时。 |
| [心智模型](references/Mental-Model-read-this-once.md) | 深度理解记忆分层逻辑。 | 架构设计或故障排查时。 |
| [记录准则](references/When-to-Write-Memory-simple-rules.md) | 判定信息价值，决定是否写入。 | 执行任务中，产生新结论时。 |
| [召回策略](references/Retrieval-Strategy-how-agents-should-recall.md) | 检索历史记忆的最佳实践。 | 任务开始前，进行 Recall 时。 |
| [Flush 机制](references/PreCompaction-Flush-why-this-exists.md) | 应对上下文溢出的主动防御。 | 上下文占用过高时。 |
| [代理手册](references/Agent-Playbook-rules-for-agents.md) | 给 Agent 的具体操作指令。 | 设置新 Agent 或重构 SOP 时。 |
| [设计哲学](references/Design-Philosophy.md) | 记忆系统核心设计原则。 | 架构设计或理解记忆逻辑时。 |
| [持久化格式](references/Durable-Memory-Format-MEMORYmd.md) | MEMORY.md 格式规范与编写指南。 | 编写或审核长期记忆文件时。 |
| [会话记忆启用](references/Enable-Session-Memory.md) | Session Memory 配置与使用指南。 | 配置新 Agent 会话记忆时。 |
| [隐私规则](references/Privacy-Rules.md) | 私密信息处理红线。 | 处理用户隐私或敏感数据时。 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.