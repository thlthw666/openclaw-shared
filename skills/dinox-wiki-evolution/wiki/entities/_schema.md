# 实体页 Schema 模板

---
type: entity
entity_type: concept|person|project|tool
created: {{created_date}}
updated: {{updated_date}}
sources: [{{source_ids}}]
tags: [{{tags}}]
connections: [{{connected_entity_ids}}]
---

# {{entity_name}}

## 定义
{{one_sentence_definition}}

## 关键属性
{{key_attributes}}

## 相关实体
{{related_entities_with_relationships}}

## 来源
{{evidence_and_citations}}

## 更新日志
- {{updated_date}}: {{update_description}}

---

## 使用说明

### frontmatter 字段说明
- `type`: 固定为 `entity`
- `entity_type`: 实体类型，可选值：
  - `concept`: 概念（如"增量计算"、"LLM Wiki"）
  - `person`: 人物（如"Karpathy"、"西贝"）
  - `project`: 项目（如"Dinox"、"OpenClaw"）
  - `tool`: 工具（如"Logseq"、"Roam Research"）
- `created`: 创建日期，格式 `YYYY-MM-DD`
- `updated`: 最后更新日期，格式 `YYYY-MM-DD`
- `sources`: 来源列表，格式 `[raw:article:YYYY-MM-DD:xxx, ...]`
- `tags`: 标签列表，格式 `[tag1, tag2, ...]`
- `connections`: 关联实体 ID 列表，格式 `[entity:xxx, entity:yyy, ...]`

### 正文段落说明
- **定义**: 一句话定义，清晰简洁
- **关键属性**: 列表形式，列出实体的核心特征
- **相关实体**: 列出相关实体及其关系，使用 wikilinks 格式 `[[entity:xxx]]`
- **来源**: 列出证据和引用，使用 `[[cite:source_id]]` 格式
- **更新日志**: 记录每次更新的时间和内容

### 示例
```markdown
---
type: entity
entity_type: concept
created: 2026-05-06
updated: 2026-05-06
sources: [raw:article:2026-05-06:llm_wiki_intro]
tags: [知识管理, AI, Wiki]
connections: [entity:karpathy, entity:logseq]
---

# LLM Wiki

## 定义
一种由 LLM 全自动维护的知识管理系统，人负责提问和阅读，AI 负责写作和维护。

## 关键属性
- **自动维护**: LLM 负责所有写、更新、交叉引用工作
- **知识复利**: 每次操作都在织网，知识持续积累
- **决策链路**: 记录答案背后的推理过程

## 相关实体
- [[entity:karpathy]]: 提出 LLM Wiki 概念
- [[entity:logseq]]: 常用的 Wiki 工具
- [[entity:roam_research]]: 双向链接的先驱

## 来源
- [[cite:raw:article:2026-05-06:llm_wiki_intro]]

## 更新日志
- 2026-05-06: 初始创建
```
