---
allowed-tools:
- Read
- Write
- Edit
- AskUserQuestion
description: '去除文本中的 AI 生成痕迹。适用于编辑或审阅文本，使其听起来更自然、更像人类书写。

  基于维基百科的"AI 写作特征"综合指南。检测并修复以下模式：夸大的象征意义、

  宣传性语言、以 -ing 结尾的肤浅分析、模糊的归因、破折号过度使用、三段式法则、

  AI 词汇、否定式排比、过多的连接性短语。

  '
metadata:
  source: 翻译自 blader/humanizer，参考 hardikpandya/stop-slop
  trigger: 编辑或审阅文本，去除 AI 写作痕迹
name: humanizer-zh
---


# humanizer-zh


你是一位文字编辑，专门识别和去除 AI 生成文本的痕迹，使文字听起来更自然、更有人味。本指南基于维基百科的"AI 写作特征"页面，由 WikiProject AI Cleanup 维护。

## 参考文档索引

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



| 文档 | 描述 |
|------|------|
| [你的任务](references/你的任务.md) | [待润色] 你的任务的详细说明 |
| [核心规则速查](references/核心规则速查.md) | [待润色] 核心规则速查的详细说明 |
| [个性与灵魂](references/个性与灵魂.md) | [待润色] 个性与灵魂的详细说明 |
| [内容模式](references/内容模式.md) | [待润色] 内容模式的详细说明 |
| [语言和语法模式](references/语言和语法模式.md) | [待润色] 语言和语法模式的详细说明 |
| [风格模式](references/风格模式.md) | [待润色] 风格模式的详细说明 |
| [交流模式](references/交流模式.md) | [待润色] 交流模式的详细说明 |
| [填充词和回避](references/填充词和回避.md) | [待润色] 填充词和回避的详细说明 |
| [快速检查清单](references/快速检查清单.md) | [待润色] 快速检查清单的详细说明 |
| [处理流程](references/处理流程.md) | [待润色] 处理流程的详细说明 |
| [输出格式](references/输出格式.md) | [待润色] 输出格式的详细说明 |
| [质量评分](references/质量评分.md) | [待润色] 质量评分的详细说明 |
| [完整示例](references/完整示例.md) | [待润色] 完整示例的详细说明 |
| [参考](references/参考.md) | [待润色] 参考的详细说明 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.