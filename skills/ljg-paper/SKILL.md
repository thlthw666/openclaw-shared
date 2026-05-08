---
description: 'Paper reader for non-academics. Takes a paper and extracts its ideas
  for personal use. Focuses on understanding, not academic critique. Use when user
  shares an arxiv link, paper URL, PDF, or asks to analyze a research paper. Trigger
  words: ''读论文'', ''分析论文'', ''paper'', or when user shares an academic paper.'
metadata: {}
name: ljg-paper
user_invocable: true
version: 4.4.0
---



# ljg-paper


读论文不是做学术，是猎取思想。把别人的发现拆解成自己能用的认知。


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

| 文档 | 描述 |
|------|------|
| [格式约束](references/格式约束.md) | [待润色] 格式约束的详细说明 |
| [红线（每条必须过）](references/红线每条必须过.md) | [待润色] 红线（每条必须过）的详细说明 |
| [写作原则](references/写作原则.md) | [待润色] 写作原则的详细说明 |
| [工具箱（选用）](references/工具箱选用.md) | [待润色] 工具箱（选用）的详细说明 |
| [执行](references/执行.md) | [待润色] 执行的详细说明 |
| [验收](references/验收.md) | [待润色] 验收的详细说明 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.