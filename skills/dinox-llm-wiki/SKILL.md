---
based_on: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
category: research
description: 当用户提到「知识库」「Wiki」「新建知识库」「创建 Wiki」「初始化 Wiki」「LLM Wiki」「素材摄入」「知识查询」「知识库审计」「一致性检查」「归档对话」「记下来」「存入知识库」「Dinox
  Wiki」时使用此 Skill。
metadata: {}
name: dinox-llm-wiki
tags:
- wiki
- knowledge-base
- dinox
- research
- notes
version: 1.0.0
---


# Dinox Wiki — 知识库系统

基于 [Andrej Karpathy 的 LLM Wiki 模式](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)。

在 Dinox 中构建持久化、可复合增长的知识库。

---

## 核心概念

**传统 RAG**：每次查询从零开始检索，知识不复合。

**Wiki 模式**：知识**编译一次、持续维护**——交叉引用已经建好，矛盾已经标记，综合分析反映全部素材。

**分工**：人类策划素材方向、指导分析重点；Agent 负责摘要、交叉引用、归档，维护一致性。

---

## 前置条件

1. **dinox CLI 可用**：运行 `dino info` 确认 CLI 已安装
2. **已登录**：运行 `dino auth status` 确认已登录
3. **使用 boxes**：Dinox Wiki 使用 `boxes` 参数指定知识库盒子

---

## 文件夹结构

Dinox Wiki 使用笔记的 `tags` 和 `box` 字段模拟文件夹结构：

| 模拟文件夹 | 标签 | 说明 |
|-----------|------|------|
| 原始素材 | `raw` | 只读——Agent 不修改已有素材 |
| 实体页 | `entity` | 人物、组织、产品、工具 |
| 概念页 | `concept` | 主题、技术、方法论 |
| 对比分析 | `comparison` | 并排分析，表格形式优先 |
| 查询归档 | `query` | 值得保留的深度分析 |
| 系统笔记 | `system` | schema、index、log |

---

## 系统笔记

| 笔记类型 | 标签 | 用途 |
|---------|------|------|
| `schema.md` | `system:schema` | 结构约定、领域定义 |
| `index.md` | `system:index` | 内容目录 |
| `log.md` | `system:log` | 操作日志 |

---

## CLI 核心命令

### 笔记操作

```bash
# 创建笔记
dino note create --title "笔记标题" --tags "concept,ai" --box "ai-wiki" --content "内容"

# 搜索笔记
dino note search "关键词" --limit 10 --format json

# 读取笔记
dino note detail <note_id> --format json

# 更新笔记
dino note update <note_id> --title "新标题" --content "新内容"

# 删除笔记
dino note delete <note_id>
```

### 盒子操作

```bash
# 列出所有盒子
dino box list --format json

# 列出盒子中的笔记
dino note search "" --boxes "ai-wiki" --format json
```

### 图谱操作

```bash
# 获取反向链接（引用当前笔记的笔记）
dino graph backlinks <note_id> --format json

# 获取正向链接（当前笔记引用的笔记）
dino graph outlinks <note_id> --format json

# 获取相关笔记
dino graph related <note_id> --format json
```

---

## 工作流程

### 1. 初始化 Wiki

当用户要求创建知识库时：

① **询问并确认知识库名称**：

> 建议将知识库命名为 `[名称]-wiki`（小写、连字符分隔）。
> 确认名称后我将开始创建。

② **创建 schema.md**：

```bash
dino note create \
  --title "schema.md" \
  --tags "system:schema" \
  --box "<知识库名称>" \
  --content "# [知识库名称] Schema

## 领域定义
- 主题：
- 范围：

## fileId 注册表
| 笔记 | note_id |
|------|---------|
| schema.md | NOTE_ID |
| index.md | - |
| log.md | - |

## 创建时间
$(date '+%Y-%m-%d')
"
```

③ **创建 index.md**：

```bash
dino note create \
  --title "index.md" \
  --tags "system:index" \
  --box "<知识库名称>" \
  --content "# [知识库名称] Index

## 实体 (entities)
-

## 概念 (concepts)
-

## 对比 (comparisons)
-

## 查询 (queries)
"
```

④ **创建 log.md**：

```bash
dino note create \
  --title "log.md" \
  --tags "system:log" \
  --box "<知识库名称>" \
  --content "# [知识库名称] Log

## 操作日志

"
```

⑤ **注册到 boxes**：

确保盒子存在：
```bash
dino box list --format json | grep "<知识库名称>"
```

---

### 2. Ingest（知识摄入）

当用户提供文章/内容要存入知识库时：

① **分析内容**：
- 识别关键实体（人物、组织、产品、工具）
- 识别关键概念（技术、方法论、主题）
- 识别对比需求

② **存入 raw/**：

```bash
dino note create \
  --title "source-title.md" \
  --tags "raw" \
  --box "<知识库名称>" \
  --content "来源: [URL]

## 原始内容摘要
[核心要点]
"
```

③ **创建或更新 Wiki 页面**：

实体页：
```bash
dino note create \
  --title "实体名.md" \
  --tags "entity" \
  --box "<知识库名称>" \
  --content "## 实体名

### 定义
[定义]

### 相关概念
- → 相关概念1
- → 相关概念2

### 来源
→ source-title
"
```

概念页：
```bash
dino note create \
  --title "概念名.md" \
  --tags "concept" \
  --box "<知识库名称>" \
  --content "## 概念名

### 定义
[定义]

### 用途
[用途]

### 相关实体
- → 实体1
- → 实体2

### 来源
→ source-title
"
```

④ **建立交叉引用**：
- 在新页面中添加 `→ 页面标题` 引用其他相关页面
- 更新已有页面的相关链接

⑤ **更新 index.md**：

```bash
dino note search "index.md" --boxes "<知识库名称>" --format json
# 找到 index.md 的 note_id

dino note update <index_note_id> --content "更新后的 index 内容"
```

⑥ **更新 log.md**：

```bash
dino note update <log_note_id> --content "追加: ## [日期] ingest - 新建 X 页"
```

---

### 3. Query（知识查询）

当用户提问时：

① **读取 index.md**：

```bash
dino note search "index.md" --boxes "<知识库名称>" --format json
```

② **读取相关笔记**：

```bash
dino note search "关键词" --boxes "<知识库名称>" --limit 10 --format json
```

③ **跨页面综合分析**：

- 每个关键论点标注来源：`→ 页面标题`
- 检测矛盾：若两个页面在同一点有不同说法，明确标出

示例：
```
Transformer 的核心是 Self-Attention 机制（→ self-attention），
与 RNN 相比可以并行计算（→ transformer-vs-rnn）。
```

④ **判断是否归档**：
- 答案是深度分析或重要发现 → 询问用户是否存入 queries
- 简单事实查询 → 不归档

---

### 4. Lint（一致性检查）

当用户要求审计知识库时：

① **列出所有笔记**：

```bash
dino note search "" --boxes "<知识库名称>" --limit 50 --format json
```

② **检查矛盾**：
- 读取同主题页面
- 标记冲突的声明

③ **检查孤立页面**：
- 用 `dino graph backlinks <note_id>` 检查引用
- 找出没有被任何其他页面引用的页面

④ **检查 Index 完整性**：
- 确保每个 Wiki 页面都出现在 index.md 中

⑤ **报告发现**：
- 列出矛盾、孤立页面、数据空白

---

### 5. Archive（归档对话）

当用户说「把刚才说的存进去」「存入知识库」时：

① **识别要存的内容**：
- 最近相关对话轮次
- 用户明确指定的结论段落

② **判断内容类型**：

| 内容特征 | 类型 | 标签 |
|---------|------|------|
| 概念解释、技术原理 | `concept` | 概念页 |
| 两个或多个事物的对比 | `comparison` | 对比页 |
| 深度分析结论 | `query` | 查询页 |

③ **生成并保存笔记**：

```bash
dino note create \
  --title "<标题>.md" \
  --tags "<类型>" \
  --box "<知识库名称>" \
  --content "## 内容

[整理后的内容]

### 来源
来自 [日期] 的讨论
"
```

④ **更新 index.md + log.md**：

---

## 交叉引用

使用 `→ 页面标题` 标记引用其他 Wiki 页面：

```
Transformer 的核心是 Self-Attention（→ self-attention）。
这与 RNN 的顺序计算不同（→ rnn-limitations）。
```

---

## 命名规范

- **笔记标题**：小写加连字符，如 `transformer-architecture.md`
- **标签**：纯小写，如 `concept`、`entity`、`raw`
- **盒子名称**：小写加连字符，如 `ai-wiki`、`invest-wiki`

---

## 注意事项

- **不要修改 raw 笔记**：素材是不可变的，修正写在 Wiki 页面中
- **每次操作都更新 index.md 和 log.md**：跳过会让知识库退化
- **不要创建没有交叉引用的页面**：孤立页面等于不存在
- **摘要要简洁**：一个 Wiki 页面应该 30 秒内可扫读

---

## 与 youdaonote-wiki 的差异

| 特性 | youdaonote-wiki | dinox-wiki |
|------|-----------------|------------|
| 存储 | 有道云笔记云端 | Dinox 本地 + 云端 |
| 知识库标识 | 文件夹 | box（盒子） |
| 笔记分类 | 文件夹路径 | tags（标签） |
| 交叉引用 | → 页面标题 | → 页面标题 |
| 索引维护 | 手动更新 index.md | 手动更新 index.md |

---

## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 非知识库相关的 Dinox 操作（使用 `dinox-cli` 技能）
- 需要其他专门技能处理的任务

遇到以上情况，应路由到其他技能或明确告知用户。
