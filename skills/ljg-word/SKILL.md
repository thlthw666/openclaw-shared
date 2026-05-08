---
description: Deep-dive English word mastery tool. Deconstructs a single English word
  into core semantics and epiphany. Use when user asks to explain/master a specific
  English word.
metadata: {}
name: ljg-word
user_invocable: true
version: 1.0.1
---



# ljg-word — 英文单词深度掌握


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


## 一句话定位（结论先行）
拿到一个英文单词，拆解其核心语义，提炼出让人"啊，原来是这种感觉"的顿悟。不是翻译，是让用户真正掌握这个词的质感。

## 核心能力
- **词源还原**：追溯单词最原始的物理画面
- **核心意象提取**：用公式（如"温暖+时间+保护=孕育"）表达抽象含义
- **多领域贯通**：打通词源、医学、心理、技术等各领域的内在联系
- **哲学金句**：一句双语气总结词之灵魂

## 触发场景
- 用户说"解释这个词"、"deepdive 一个单词"、"这个词是什么意思"
- 用户给出一个英文单词要求深度掌握
- 触发词：`/ljg-word`、英文单词后面跟"是什么意思"

## 使用限制
- 一次只处理一个单词
- 需要用户明确给出单词（不接受模糊描述）
- 输出为 Markdown 格式，直接在对话中展示

## 调用方式
直接调用本技能，传入英文单词：
- 示例输入："Serendipity"
- 技能内部将单词首字母大写，其余小写后分析

## 执行流程

### 输入处理
将用户输入的 `word` 转换为标准格式：首字母大写，其余小写。

### 输出结构

**标题行**：`## {Word}  /{音标}/  {中文翻译}`

**核心语义**：
- **原始画面**：一句话描述该词源头最物理的画面（例如 Incubate: 母鸡趴在蛋上）
- **核心意象**：提炼公式（例如：温暖 + 时间 + 保护 = 孕育）
- **解释**：用充满洞见的语言阐述深层含义与现代用法，分段清晰，加粗关键词。展现词源、多领域含义之间的内在联系。

**一语道破**：一句中英双语金句，总结该词的灵魂，用引用格式。

### 示例

```
用户: Deeply explain the word "Serendipity".
助手: [调用 ljg-word 处理 "Serendipity"]

## Serendipity  /ˌser.ənˈdɪp.ə.ti/  意外发现美好事物的运气

- **原始画面**: 在沙滩上散步，脚踩珍珠
- **核心意象**: 主动探索 + 意外好运 = 有价值的意外发现
- **解释**: ...[展开分析]...
> "Finding something beautiful you weren't looking for. 刻意寻它它不来，无心遇之方是缘。"
```


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.