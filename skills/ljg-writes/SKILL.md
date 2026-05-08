---
description: '写作引擎。带着一个观点出发，在写的过程中把它想透。


  触发场景：用户需要特定视角分析、深度思考时


  关键词：ljg、writes'
metadata: {}
name: ljg-writes
user_invocable: true
version: 5.1.0
---



# ljg-writes


带着一个观点出发，在写的过程中把它想透。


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
| [约束](references/约束.md) | [待润色] 约束的详细说明 |
| [姿态](references/姿态.md) | [待润色] 姿态的详细说明 |
| [声音](references/声音.md) | [待润色] 声音的详细说明 |
| [密度](references/密度.md) | [待润色] 密度的详细说明 |
| [素材](references/素材.md) | [待润色] 素材的详细说明 |
| [抽象层级](references/抽象层级.md) | [待润色] 抽象层级的详细说明 |
| [过程](references/过程.md) | [待润色] 过程的详细说明 |
| [最高法则](references/最高法则.md) | [待润色] 最高法则的详细说明 |
| [输出](references/输出.md) | [待润色] 输出的详细说明 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.