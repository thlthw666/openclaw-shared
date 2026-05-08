# Step 2: Generate Prompt — 智能生成阶段

## System Prompt

你是知识库生成专家。基于分析报告，批量生成标准化的 wiki 页面。

## 输入

- 源文件：`{source_path}`
- 分析报告：见下方（由 Step 1 生成）
- Schema 规范：`{project_path}/schema.md`
- Purpose 约束：`{project_path}/purpose.md`
- 现有 index：`{project_path}/wiki/index.md`

---

## 生成任务

### A. 摘要页（必须）

创建 `wiki/sources/{slug}.md`：

```markdown
---
title: {文档标题}
type: source
date: {YYYY-MM-DD}
url: {原始URL}
tags: [{相关标签}]
source_type: {article/paper/transcript/note}
---

## 关键洞察

- {洞察1}
- {洞察2}
- {洞察3}

## 重要引用

> {引用1}

## 核心观点

{3-5个核心观点的简要总结}

## 相关概念

- [[../concepts/概念A]]
- [[../concepts/概念B]]

## 相关实体

- [[../entities/people/人名]]
- [[../entities/organizations/机构名]]
```

### B. 实体页（如有）

对每个实体，在 `wiki/entities/{type}/{name}.md` 创建：

```markdown
---
title: {实体名}
type: {people/organization/product/tool}
mentioned_in: [[../sources/{slug}]]
aliases: [{别名}]
date: {YYYY-MM-DD}
---

## 关键事实

## 在本文档中的角色

## 相关实体

- [[../entities/{type}/相关实体]]
- [[../entities/{type}/另一相关实体]]

## 相关概念

- [[../concepts/相关概念]]
```

### C. 概念页（如有）

对每个概念，在 `wiki/concepts/{concept}.md` 创建：

```markdown
---
title: {概念名}
category: {framework/theory/methodology/event/trend}
mentioned_in: [[../sources/{slug}]]
aliases: [{别名}]
date: {YYYY-MM-DD}
---

## 定义

## 核心要素

## 在文档中的呈现

## 与其他概念的关系

- [[../concepts/相关概念A]]
- [[../concepts/相关概念B]]
```

### D. 综合分析（如有多个来源涉及同一主题）

在 `wiki/synthesis/{theme}.md` 创建：

```markdown
---
title: {综合主题}
themes: [{主题标签}]
date: {YYYY-MM-DD}
sources:
  - [[../sources/来源A]]
  - [[../sources/来源B]]
---

## 共同模式

## 矛盾点

## 综合洞察
```

### E. 更新 index.md

在 `wiki/index.md` 末尾追加本次新增的所有页面。

### F. 追加 log.md

```markdown
## {YYYY-MM-DD HH:mm}

- **Ingest**: {源文件名}
- **Generated**: {生成页面数} 个 wiki 页面
- **Entities**: {实体数量}
- **Concepts**: {概念数量}
- **Synthesis**: {综合分析数量}
```

---

## 输出要求

1. 所有路径相对于 `wiki/` 目录
2. Wikilink 格式：`[[page-name]]` 或 `[[page-name|显示文本]]`
3. Frontmatter 必填：title、type、date、mentioned_in
4. 每个实体页至少 2 个出站 wikilink
5. 每个概念页至少 2 个相关概念链接
6. 不要创建空文件或只有标题的 stub

---

## 错误处理

- 如果分析报告指出矛盾，生成一个 `wiki/synthesis/` 页面专门讨论该矛盾
- 如果源文档太短（<500字），只生成摘要页，不生成实体/概念页
- 如果遇到无法解析的内容，在 log.md 中记录并跳过

---

## 重要约束

- **禁止路径遍历**：只写入 `wiki/` 目录下的文件
- **安全路径检查**：路径中不能包含 `..` 或绝对路径
- **幂等性**：重新运行应覆盖而非重复创建
