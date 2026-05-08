# 查询页 Schema 模板

---
type: query
created: {{created_date}}
updated: {{updated_date}}
ask_count: {{ask_count}}
first_asked: {{first_asked_date}}
last_asked: {{last_asked_date}}
sources: [{{source_entity_ids}}]
---

# Q: {{question_text}}

## 最终答案
{{synthesized_answer}}

## 答案来源
{{source_list_with_citations}}

## 回答历史
| 日期 | 答案 | 来源 |
|------|------|------|
| {{date_1}} | {{answer_1}} | [[cite:{{source_1}}]] |
| {{date_2}} | {{answer_2}} | [[cite:{{source_2}}]] |

## 提问次数
{{ask_count}}

## 更新日志
- {{updated_date}}: {{update_description}}

---

## 使用说明

### frontmatter 字段说明
- `type`: 固定为 `query`
- `created`: 创建日期，格式 `YYYY-MM-DD`
- `updated`: 最后更新日期，格式 `YYYY-MM-DD`
- `ask_count`: 提问次数（整数）
- `first_asked`: 首次提问日期，格式 `YYYY-MM-DD`
- `last_asked`: 最后一次提问日期，格式 `YYYY-MM-DD`
- `sources`: 答案来源的实体 ID 列表，格式 `[entity:xxx, decision:yyy, ...]`

### 正文段落说明
- **问题**: 标题格式为 `Q: {问题原文}`
- **最终答案**: 综合所有来源后的最终答案，使用 `[[cite:source_id]]` 标记来源
- **答案来源**: 列出所有参考的实体、决策、摘要页面
- **回答历史**: 表格形式记录每次回答的时间、内容、来源
- **提问次数**: 显示这个问题被问了多少次
- **更新日志**: 记录每次更新的时间和内容

### 归档条件
满足以下任一条件时，应将查询归档为 query 页面：
- 提问次数 ≥ 3 次
- 答案涉及多个实体或决策的综合
- 答案具有长期参考价值

### 示例
```markdown
---
type: query
created: 2026-05-06
updated: 2026-05-06
ask_count: 5
first_asked: 2026-05-01
last_asked: 2026-05-06
sources: [entity:llm_wiki, entity:karpathy, decision:use_dinox]
---

# Q: 如何实现 LLM Wiki？

## 最终答案
实现 LLM Wiki 需要三个核心组件：

1. **存储后端**: 使用支持 Markdown 和双向链接的工具（如 Dinox）[[cite:decision:use_dinox]]
2. **三层架构**: raw/（原始素材）、wiki/（蒸馏知识）、system/（系统层）[[cite:entity:llm_wiki]]
3. **三大操作**: Ingest（摄入）、Query（查询）、Lint（体检）[[cite:entity:karpathy]]

关键是让 LLM 全自动维护知识库，人只负责提问和阅读。

## 答案来源
- [[entity:llm_wiki]]: LLM Wiki 的核心概念
- [[entity:karpathy]]: 提出 LLM Wiki 的三大操作
- [[decision:use_dinox]]: 选择 Dinox 作为存储后端的决策

## 回答历史
| 日期 | 答案 | 来源 |
|------|------|------|
| 2026-05-01 | 需要 Markdown 工具和 LLM | [[cite:entity:llm_wiki]] |
| 2026-05-03 | 三层架构 + 三大操作 | [[cite:entity:karpathy]] |
| 2026-05-06 | 完整实现方案（当前答案） | [[cite:decision:use_dinox]] |

## 提问次数
5

## 更新日志
- 2026-05-06: 补充 Dinox 作为存储后端的决策
- 2026-05-03: 补充三大操作的说明
- 2026-05-01: 初始创建
```
