# 决策页 Schema 模板

---
type: decision
created: {{created_date}}
updated: {{updated_date}}
status: active|revoked|superseded
revoked_if: {{revocation_conditions}}
sources: [{{source_ids}}]
related_decisions: [{{related_decision_ids}}]
---

# {{decision_title}}

## 背景
{{decision_background}}

## 考虑过的选项
1. **{{option_1_name}}**
   - 优点: {{option_1_pros}}
   - 缺点: {{option_1_cons}}

2. **{{option_2_name}}**
   - 优点: {{option_2_pros}}
   - 缺点: {{option_2_cons}}

3. **{{option_3_name}}**
   - 优点: {{option_3_pros}}
   - 缺点: {{option_3_cons}}

## 最终决定
{{final_decision}}

## 决策理由
{{decision_rationale}}

## 证据
{{supporting_evidence}}

## 撤销条件
{{revocation_conditions_detail}}

## 相关决策
{{related_decisions_list}}

## 更新日志
- {{updated_date}}: {{update_description}}

---

## 使用说明

### frontmatter 字段说明
- `type`: 固定为 `decision`
- `created`: 创建日期，格式 `YYYY-MM-DD`
- `updated`: 最后更新日期，格式 `YYYY-MM-DD`
- `status`: 决策状态，可选值：
  - `active`: 当前有效
  - `revoked`: 已撤销
  - `superseded`: 被新决策取代
- `revoked_if`: 撤销条件简述
- `sources`: 来源列表，格式 `[raw:article:YYYY-MM-DD:xxx, ...]`
- `related_decisions`: 相关决策 ID 列表，格式 `[decision:xxx, decision:yyy, ...]`

### 正文段落说明
- **背景**: 描述做出决策时的背景和问题
- **考虑过的选项**: 列出所有考虑过的选项，每个选项包含优点和缺点
- **最终决定**: 明确说明最终选择的方案
- **决策理由**: 解释为什么选择这个方案
- **证据**: 列出支持决策的证据，使用 `[[cite:source_id]]` 格式
- **撤销条件**: 明确说明在什么条件下这个决策会被推翻
- **相关决策**: 列出相关的其他决策，使用 wikilinks 格式 `[[decision:xxx]]`
- **更新日志**: 记录每次更新的时间和内容

### 示例
```markdown
---
type: decision
created: 2026-05-06
updated: 2026-05-06
status: active
revoked_if: 发现更好的知识管理工具
sources: [raw:article:2026-05-06:dinox_design]
related_decisions: [decision:use_markdown, decision:use_llm]
---

# 使用 Dinox 作为 LLM Wiki 的存储后端

## 背景
需要为 LLM Wiki 选择一个存储后端，要求支持多 box、Markdown 格式、CLI 操作。

## 考虑过的选项
1. **Logseq**
   - 优点: 成熟的双向链接系统，社区活跃
   - 缺点: 不支持多 box，CLI 操作不便

2. **Roam Research**
   - 优点: 双向链接的先驱，功能强大
   - 缺点: 闭源，价格昂贵，不支持本地存储

3. **Dinox**
   - 优点: 支持多 box，CLI 友好，本地存储，Markdown 格式
   - 缺点: 社区较小，功能相对简单

## 最终决定
选择 Dinox 作为 LLM Wiki 的存储后端。

## 决策理由
- Dinox 的多 box 机制完美匹配 LLM Wiki 的分层需求（raw/ vs wiki/）
- CLI 友好，便于自动化脚本操作
- 本地存储，数据安全可控
- Markdown 格式，便于 LLM 读写

## 证据
- [[cite:raw:article:2026-05-06:dinox_design]]
- [[cite:raw:doc:2026-05-06:dinox_cli_manual]]

## 撤销条件
- 发现更好的知识管理工具，同时支持多 box、CLI、本地存储
- Dinox 停止维护或出现严重 bug

## 相关决策
- [[decision:use_markdown]]: 使用 Markdown 作为知识格式
- [[decision:use_llm]]: 使用 LLM 自动维护知识库

## 更新日志
- 2026-05-06: 初始创建
```
