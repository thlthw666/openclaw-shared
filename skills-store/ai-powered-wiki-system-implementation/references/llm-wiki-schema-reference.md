# LLM Wiki Schema 参考

本文档定义 LLM Wiki 系统中各类页面的 schema 结构。

## 实体页 Schema (entities/_schema.md)

```yaml
type: entity
fields:
  name:
    type: string
    required: true
    description: 实体名称
  
  type:
    type: enum
    values: [person, concept, project, organization, technology]
    required: true
    description: 实体类型
  
  summary:
    type: text
    required: true
    description: 一句话概括
  
  description:
    type: markdown
    required: true
    description: 详细描述
  
  related:
    type: list[wikilink]
    required: false
    description: 相关实体链接
  
  sources:
    type: list[wikilink]
    required: true
    description: 信息来源（指向 summaries/）
  
  first_mentioned:
    type: date
    required: true
    description: 首次提及日期
  
  last_updated:
    type: date
    required: true
    description: 最后更新日期
```

**示例**：
```markdown
---
type: entity
name: "概念X"
entity_type: concept
summary: "一种新的编程范式"
first_mentioned: 2024-01-15
last_updated: 2024-01-15
---

# 概念X

## 概述
概念X 是一种...

## 核心特性
- 特性1
- 特性2

## 相关概念
- [[concept-y]]
- [[technology-z]]

## 信息来源
- [[summaries/article-123]]
- [[summaries/tweet-456]]
```

---

## 决策页 Schema (decisions/_schema.md)

```yaml
type: decision
fields:
  title:
    type: string
    required: true
    description: 决策标题
  
  context:
    type: markdown
    required: true
    description: 决策背景
  
  options_considered:
    type: list[object]
    required: true
    description: 考虑过的选项
    fields:
      - name: string
      - pros: list[string]
      - cons: list[string]
  
  decision:
    type: string
    required: true
    description: 最终决定
  
  reasoning:
    type: markdown
    required: true
    description: 决策理由
  
  date:
    type: date
    required: true
    description: 决策日期
  
  revoked_if:
    type: markdown
    required: false
    description: 在什么条件下会被推翻
  
  related_decisions:
    type: list[wikilink]
    required: false
    description: 相关决策
  
  evidence:
    type: list[wikilink]
    required: true
    description: 支持证据
```

**示例**：
```markdown
---
type: decision
title: "选择技术栈A而非技术栈B"
date: 2024-01-15
---

# 决策：选择技术栈A

## 背景
我们需要为新项目选择技术栈...

## 考虑的选项

### 选项1：技术栈A
**优点**：
- 优点1
- 优点2

**缺点**：
- 缺点1

### 选项2：技术栈B
**优点**：
- 优点1

**缺点**：
- 缺点1
- 缺点2

## 最终决定
选择技术栈A

## 决策理由
基于以下考虑...

## 推翻条件
如果出现以下情况，需要重新评估：
- 条件1
- 条件2

## 相关决策
- [[decision-002]]

## 支持证据
- [[entities/technology-a]]
- [[summaries/article-789]]
```

---

## 查询页 Schema (queries/_schema.md)

```yaml
type: query
fields:
  question:
    type: string
    required: true
    description: 问题原文
  
  answer:
    type: markdown
    required: true
    description: 最终答案
  
  sources:
    type: list[wikilink]
    required: true
    description: 答案来源
  
  first_asked:
    type: date
    required: true
    description: 首次提出日期
  
  ask_count:
    type: integer
    required: true
    description: 被问次数
  
  last_asked:
    type: date
    required: true
    description: 最近一次提问
```

**示例**：
```markdown
---
type: query
question: "如何实现X功能？"
first_asked: 2024-01-15
ask_count: 3
last_asked: 2024-01-20
---

# 如何实现X功能？

## 答案
实现X功能需要以下步骤：
1. 步骤1
2. 步骤2

## 信息来源
- [[entities/concept-x]]
- [[decisions/decision-001]]
- [[summaries/article-123]]
```

---

## 摘要页 Schema (summaries/_schema.md)

```yaml
type: summary
fields:
  source_url:
    type: url
    required: false
    description: 原始素材 URL
  
  source_type:
    type: enum
    values: [article, tweet, doc, video, podcast]
    required: true
    description: 素材类型
  
  title:
    type: string
    required: true
    description: 素材标题
  
  summary:
    type: markdown
    required: true
    description: 摘要内容
  
  key_points:
    type: list[string]
    required: true
    description: 关键要点
  
  entities_mentioned:
    type: list[wikilink]
    required: true
    description: 提及的实体
  
  date:
    type: date
    required: true
    description: 摄入日期
```
