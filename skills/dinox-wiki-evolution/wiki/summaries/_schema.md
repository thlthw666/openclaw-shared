# 摘要页 Schema 模板

---
type: summary
created: {{created_date}}
updated: {{updated_date}}
source_url: {{source_url}}
source_type: article|tweet|doc|meeting|video
tags: [{{tags}}]
---

# {{source_title}}

## 摘要
{{one_paragraph_summary}}

## 关键要点
1. {{key_point_1}}
2. {{key_point_2}}
3. {{key_point_3}}

## 原文链接
{{source_url}}

## 更新日志
- {{updated_date}}: {{update_description}}

---

## 使用说明

### frontmatter 字段说明
- `type`: 固定为 `summary`
- `created`: 创建日期，格式 `YYYY-MM-DD`
- `updated`: 最后更新日期，格式 `YYYY-MM-DD`
- `source_url`: 原文链接（URL 或本地路径）
- `source_type`: 素材类型，可选值：
  - `article`: 文章（公众号、博客等）
  - `tweet`: 推文（Twitter、微博等）
  - `doc`: 文档（PDF、Word 等）
  - `meeting`: 会议记录
  - `video`: 视频（YouTube、B站等）
- `tags`: 标签列表，格式 `[tag1, tag2, ...]`

### 正文段落说明
- **标题**: 原文标题
- **摘要**: 一段话总结原文核心内容
- **关键要点**: 列表形式，列出 3-5 个关键要点
- **原文链接**: 原文的 URL 或本地路径
- **更新日志**: 记录每次更新的时间和内容

### 与 raw/ 的关系
- `summaries/` 存储在 wiki/ 下，是 AI 生成的摘要
- `raw/` 存储原始素材，不可变
- 每个 summary 页面对应一个 raw/ 文件

### 示例
```markdown
---
type: summary
created: 2026-05-06
updated: 2026-05-06
source_url: https://mp.weixin.qq.com/s/xxx
source_type: article
tags: [知识管理, LLM, Wiki]
---

# LLM Wiki：让 AI 帮你管理知识库

## 摘要
本文介绍了 Karpathy 提出的 LLM Wiki 概念，核心思想是让 LLM 全自动维护知识库，人只负责提问和阅读。文章详细讲解了三层架构（raw/、wiki/、system/）和三大操作（Ingest、Query、Lint），并给出了实现建议。

## 关键要点
1. **角色反转**: 传统 Wiki 是人写 AI 读，LLM Wiki 是 AI 写人读
2. **三层架构**: raw/（原始素材）、wiki/（蒸馏知识）、system/（系统层）
3. **三大操作**: Ingest（摄入素材）、Query（查询知识）、Lint（质量检查）
4. **知识复利**: 每次操作都在织网，知识持续积累
5. **决策链路**: 不只记录答案，还记录答案背后的推理过程

## 原文链接
https://mp.weixin.qq.com/s/xxx

## 更新日志
- 2026-05-06: 初始创建
```

### 命名规范
摘要页面的文件名应遵循以下格式：
- 文章: `summary:article:YYYY-MM-DD:title_slug.md`
- 推文: `summary:tweet:YYYY-MM-DD:author_slug.md`
- 文档: `summary:doc:YYYY-MM-DD:doc_name_slug.md`
- 会议: `summary:meeting:YYYY-MM-DD:meeting_name_slug.md`
- 视频: `summary:video:YYYY-MM-DD:video_title_slug.md`

其中 `title_slug` 是标题的 URL 友好版本（小写、下划线分隔）。
