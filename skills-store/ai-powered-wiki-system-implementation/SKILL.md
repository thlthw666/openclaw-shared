---
name: "llm-wiki-system-implementation"
description: "如何实现一个完整的 LLM Wiki 知识管理系统，具备 AI 全自动维护能力。适用于：构建个人知识库、第二大脑系统、AI 驱动的 Wiki、知识图谱管理工具；当用户提到 LLM Wiki、知识管理、双向链接、自动摘要、知识蒸馏、决策记录、查询归档、Wiki 质检、索引维护、时间线日志、实体页面、交叉引用、Zettelkasten、个人知识管理、PKM、second brain、memex、或任何涉及'让 AI 自动维护知识库'的场景时使用此技能。"
metadata: { "openclaw": { "emoji": "🧠" } }
---

# LLM Wiki 系统完整实现

帮助你构建一个由 AI 全权维护的知识管理系统，实现从原始素材到结构化知识的自动蒸馏。

## 何时使用此技能

- 需要构建个人知识库或团队 Wiki，希望 AI 自动维护而非手工编辑
- 想要实现类似 Roam Research、Logseq 的双向链接和知识图谱功能
- 需要从大量原始素材（文章、推文、文档）中自动提取和组织知识
- 希望建立决策记录系统，追踪思考过程和选择理由
- 需要对知识库进行质检：发现矛盾、孤立页面、断链等问题

## 系统架构

### 三层文件夹结构

系统分为三个层级，各司其职：

```
dinox-wiki/
├── raw/                    # 原始素材柜（人类投喂）
│   ├── articles/          # 文章
│   ├── tweets/            # 推文
│   ├── docs/              # 文档
│   └── ...                # 按来源分类
│
├── wiki/                   # AI 蒸馏知识（AI 全权拥有）
│   ├── entities/          # 实体页（人物/概念/项目）
│   │   ├── _schema.md    # 实体 schema
│   │   └── ...           # 具体实体
│   ├── decisions/         # 决策记录
│   │   ├── _schema.md    # 决策 schema
│   │   └── ...           # 具体决策
│   ├── comparisons/       # 对比页
│   ├── queries/           # 高频问答归档
│   └── summaries/         # 素材摘要
│
├── system/                 # 系统层（元数据）
│   ├── index.md           # 全局索引（自动刷新）
│   ├── log.md             # 时间线日志
│   ├── purpose.md         # 使命宣言
│   └── _schema.md         # 全局 schema 定义
│
└── config/
    ├── schema.yaml        # schema 配置
    ├── lint_rules.yaml    # Lint 规则
    └── prompts/           # 操作 prompt 模板
```

**设计理由**：
- `raw/` 保持原始素材不变，作为真相源
- `wiki/` 由 AI 完全控制，人类不直接编辑
- `system/` 提供全局视图和元数据，支撑其他操作

### 核心操作

系统提供四个核心操作，形成完整的知识管理闭环。

## 实现步骤

### 1. Ingest（摄入）- 两步 CoT

摄入操作将原始素材转化为结构化知识，分两步执行：

**Step 1: Analyze（分析）**
```python
# 输入
- raw_content: 原始素材内容
- current_wiki_state: 当前 wiki 状态（index.md + 相关页面）

# 输出
{
  "key_entities": ["实体1", "实体2"],           # 关键实体列表
  "connections": ["与页面A相关", "与页面B矛盾"],  # 与现有 wiki 的连接点
  "contradictions": ["矛盾点描述"],             # 发现的矛盾
  "structure_suggestions": ["建议创建对比页"],   # Wiki 结构建议
  "affected_pages": ["page1.md", "page2.md"]   # 需要更新的页面（影响分析）
}
```

**为什么需要分析步骤**：直接生成容易遗漏现有知识的关联，分析步骤强制 LLM 先理解上下文。

**Step 2: Generate（生成）**
```python
# 输入
- analysis: 第一步的分析结果
- raw_content: 原始素材

# 输出
{
  "new_pages": {
    "entities/concept-x.md": "页面内容",
    "summaries/article-y.md": "摘要内容"
  },
  "wikilinks": [
    {"from": "page1.md", "to": "page2.md", "context": "链接上下文"}
  ],
  "index_updates": ["新增实体：概念X"],
  "log_entry": "I: [时间] 摄入 [素材], 更新了 [页面列表]"
}
```

**为什么需要生成步骤**：基于分析结果生成内容，确保新知识与现有结构一致。

### 2. Query（查询）- 三相位

查询操作不是简单的关键词搜索，而是理解意图、导航知识图谱、合成答案的过程。

**Phase 1: Navigate（导航）**
```python
# 读取 index.md，了解 wiki 结构
# 确定查询方向：需要查哪些类别的页面

def navigate(question, index):
    # 分析问题类型
    # 返回候选页面列表
    return ["entities/concept-x.md", "decisions/decision-y.md"]
```

**Phase 2: Retrieve（检索）**
```python
# 关键词搜索
# wikilinks 图谱遍历
# 读取相关页面

def retrieve(candidate_pages):
    # 读取页面内容
    # 跟随 wikilinks 扩展
    return {
        "pages": {"page1.md": "内容", "page2.md": "内容"},
        "links": [{"from": "page1", "to": "page2"}]
    }
```

**Phase 3: Synthesize（合成）**
```python
# LLM 基于检索内容生成答案
# 标记答案来源（[[cite]]）
# 判断是否需要归档为新的 queries/ 页

def synthesize(question, retrieved_content):
    answer = llm_generate(question, retrieved_content)
    sources = extract_citations(answer)
    
    # 如果是高频问题，归档
    if should_archive(question):
        create_query_page(question, answer, sources)
    
    return answer
```

**为什么需要三相位**：导航减少无关检索，检索提供证据，合成确保答案可追溯。

### 3. Lint（质检）- 常态化

质检操作发现知识库中的问题，部分自动修复，部分标记人工判断。

**检查项**：
```python
lint_checks = {
    "contradictions": {
        "description": "同一概念在不同页面的说法是否一致",
        "auto_fix": False,  # 需要人工判断
        "severity": "high"
    },
    "orphan_pages": {
        "description": "没有任何链接指向的页面",
        "auto_fix": True,   # 可以自动添加到 index
        "severity": "medium"
    },
    "broken_links": {
        "description": "指向不存在页面的链接",
        "auto_fix": True,   # 可以自动创建占位页
        "severity": "high"
    },
    "missing_entities": {
        "description": "被频繁提及但没有独立页的概念",
        "auto_fix": False,  # 需要人工确认是否创建
        "severity": "low"
    },
    "outdated_decisions": {
        "description": "决策页是否被新信息推翻",
        "auto_fix": False,  # 需要人工判断
        "severity": "high"
    }
}
```

**输出格式**：
```markdown
# Lint 报告 - 2024-01-15

## 自动修复 (3)
✅ 修复断链: [[concept-x]] → 创建占位页
✅ 添加孤立页到索引: summaries/article-y.md
✅ 修复断链: [[decision-z]] → 创建占位页

## 需要人工判断 (2)
⚠️ 矛盾检测: entities/ai.md 和 decisions/ai-strategy.md 对 AI 定义不一致
⚠️ 过时检测: decisions/use-postgres.md 可能被 decisions/use-mongodb.md 推翻
```

**为什么需要质检**：知识库会随时间积累问题，定期质检保持健康。

### 4. 特殊文件维护

**index.md 自动刷新**：
```python
def refresh_index():
    # 每次 Ingest 后触发
    # 按类别列出所有页面
    # 包含摘要和链接
    
    index_content = """
# Wiki 索引

## 实体 (15)
- [[concept-a]] - 概念A的简短描述
- [[concept-b]] - 概念B的简短描述
...

## 决策 (8)
- [[decision-x]] - 决策X的简短描述
...

## 查询归档 (23)
- [[query-y]] - 查询Y的简短描述
...
"""
    write_file("system/index.md", index_content)
```

**log.md 时间线**：
```python
def append_log(event_type, details):
    # 每次操作后追加日志
    
    log_entries = {
        "ingest": "I: [时间] 摄入 [素材], 更新了 [页面列表]",
        "query": "Q: [时间] 查询 [问题], 命中 [页面]",
        "lint": "L: [时间] 体检, 发现 [问题]"
    }
    
    entry = format_log_entry(event_type, details)
    append_file("system/log.md", entry)
```

**为什么需要这些文件**：index 提供全局视图，log 提供时间线追溯。

## 关键代码和配置

### 决策链路记录 Schema

```markdown
# decisions/_schema.md

每个决策页包含以下字段：

## context
背景：为什么需要做这个决策

## options_considered
考虑过的选项：
1. 选项A - 优点 / 缺点
2. 选项B - 优点 / 缺点
3. 选项C - 优点 / 缺点

## decision
最终决定：选择了选项X

## reasoning
决策理由：为什么选择X而不是Y或Z

## date
决策日期：2024-01-15

## revoked_if
在什么条件下会被推翻：
- 条件1
- 条件2

## related_decisions
相关决策：
- [[decision-a]] - 关系描述
- [[decision-b]] - 关系描述

## evidence
支持证据：
- [[article-x]] - 证据描述
- [[doc-y]] - 证据描述
```

### 高频查询归档 Schema

```markdown
# queries/_schema.md

每个查询页包含以下字段：

## question
问题原文

## answer
最终答案（带 [[cite]] 标记）

## sources
答案来源：
- [[page1]] - 提供了X信息
- [[page2]] - 提供了Y信息

## first_asked
首次提出日期：2024-01-10

## ask_count
被问次数：5

## last_asked
最近一次提问：2024-01-15
```

### 实体页 Schema

```markdown
# entities/_schema.md

每个实体页包含以下字段：

## 定义
简短定义（1-2句话）

## 详细描述
详细说明

## 相关实体
- [[entity-a]] - 关系描述
- [[entity-b]] - 关系描述

## 相关决策
- [[decision-x]] - 关系描述

## 来源
- [[source-1]] - 来源描述
- [[source-2]] - 来源描述

## 首次提及
日期：2024-01-10

## 最后更新
日期：2024-01-15
```

### Ingest Prompt 模板

```markdown
# config/prompts/analyze.md

你是一个知识分析专家。你的任务是分析原始素材，识别关键信息和与现有知识库的关系。

## 输入
- 原始素材内容
- 当前 wiki 状态（index.md + 相关页面）

## 输出格式
```json
{
  "key_entities": ["实体1", "实体2"],
  "connections": ["与页面A相关", "与页面B矛盾"],
  "contradictions": ["矛盾点描述"],
  "structure_suggestions": ["建议创建对比页"],
  "affected_pages": ["page1.md", "page2.md"]
}
```

## 分析要点
1. 识别核心概念和实体
2. 查找与现有知识的连接点
3. 发现潜在矛盾
4. 建议知识结构优化
5. 评估影响范围
```

```markdown
# config/prompts/generate.md

你是一个知识生成专家。基于分析结果，生成或更新 wiki 页面。

## 输入
- 分析结果
- 原始素材内容

## 输出格式
```json
{
  "new_pages": {
    "entities/concept-x.md": "页面内容（遵循 schema）",
    "summaries/article-y.md": "摘要内容"
  },
  "wikilinks": [
    {"from": "page1.md", "to": "page2.md", "context": "链接上下文"}
  ],
  "index_updates": ["新增实体：概念X"],
  "log_entry": "I: [时间] 摄入 [素材], 更新了 [页面列表]"
}
```

## 生成要点
1. 严格遵循 schema 格式
2. 使用 [[wikilink]] 语法建立链接
3. 标记信息来源 [[cite]]
4. 保持客观中立
5. 避免重复现有内容
```

### Query Prompt 模板

```markdown
# config/prompts/query_synthesize.md

你是一个知识合成专家。基于检索到的页面内容，回答用户问题。

## 输入
- 用户问题
- 检索到的页面内容
- 页面之间的链接关系

## 输出格式
```markdown
[答案内容，使用 [[page-name]] 标记来源]

---
来源：
- [[page1]] - 提供了X信息
- [[page2]] - 提供了Y信息
```

## 合成要点
1. 综合多个来源的信息
2. 明确标记每个信息的来源
3. 如果信息不足，明确说明
4. 如果发现矛盾，指出矛盾点
5. 判断是否需要归档为高频查询
```

### Lint Prompt 模板

```markdown
# config/prompts/lint_check.md

你是一个知识质检专家。检查 wiki 中的问题。

## 检查项
1. 矛盾检测：同一概念在不同页面的说法是否一致
2. 孤立页面：没有任何链接指向的页面
3. 孤儿链接：指向不存在页面的链接
4. 缺失实体：被频繁提及但没有独立页的概念
5. 过时检测：决策页是否被新信息推翻

## 输出格式
```json
{
  "auto_fixes": [
    {"type": "broken_link", "action": "创建占位页", "target": "concept-x.md"}
  ],
  "manual_review": [
    {"type": "contradiction", "severity": "high", "description": "矛盾描述", "pages": ["page1.md", "page2.md"]}
  ]
}
```

## 质检要点
1. 优先标记高严重性问题
2. 能自动修复的直接修复
3. 需要人工判断的详细说明
4. 提供修复建议
```

## 陷阱与解决方案

### ❌ 陷阱 1：直接生成，不做分析
**问题**：LLM 直接根据原始素材生成页面，容易遗漏与现有知识的关联，导致知识孤岛。

**✅ 解决方案**：强制两步 CoT，第一步必须分析与现有 wiki 的关系，第二步才生成内容。

### ❌ 陷阱 2：查询只做关键词搜索
**问题**：简单的关键词搜索无法理解用户意图，返回大量无关结果。

**✅ 解决方案**：三相位查询，先导航确定方向，再检索相关内容，最后合成答案。

### ❌ 陷阱 3：质检只报告问题，不自动修复
**问题**：每次质检都需要人工介入，维护成本高。

**✅ 解决方案**：区分可自动修复和需人工判断的问题，能自动修的直接修。

### ❌ 陷阱 4：索引手工维护
**问题**：手工维护索引容易遗漏新页面，导致索引过时。

**✅ 解决方案**：每次 Ingest 后自动刷新索引，确保索引始终最新。

### ❌ 陷阱 5：没有时间线追溯
**问题**：无法追溯知识演化过程，难以理解决策背景。

**✅ 解决方案**：维护 log.md 时间线，记录每次操作的时间、内容、影响。

### ❌ 陷阱 6：决策记录缺少"推翻条件"
**问题**：决策一旦做出就固化，即使环境变化也不更新。

**✅ 解决方案**：决策页必须包含 `revoked_if` 字段，明确在什么条件下会被推翻。

### ❌ 陷阱 7：高频查询重复计算
**问题**：相同问题每次都重新检索和合成，浪费资源。

**✅ 解决方案**：归档高频查询到 queries/ 目录，记录 ask_count，优先返回归档答案。

### ❌ 陷阱 8：子任务超时
**问题**：复杂任务（如完整调研）在子代理中运行超过 9-10 分钟会超时。

**✅ 解决方案**：
- 将大任务拆分成更小的子任务（每个 < 3 分钟）
- 成功的子任务（query.py、schemas）运行时间均在 3 分钟以内
- 调研类任务应该按单个项目拆分，而非一次性调研所有项目

## 环境和前置条件

### 依赖
- Python 3.8+
- LLM API（OpenAI、Anthropic 或本地模型）
- 文件系统读写权限

### 目录结构初始化
```bash
mkdir -p dinox-wiki/{raw,wiki,system,config/prompts}
mkdir -p dinox-wiki/wiki/{entities,decisions,comparisons,queries,summaries}
mkdir -p dinox-wiki/raw/{articles,tweets,docs}
```

### 配置文件
```yaml
# config/schema.yaml
entities:
  required_fields:
    - 定义
    - 详细描述
    - 相关实体
    - 来源
  optional_fields:
    - 相关决策
    - 首次提及
    - 最后更新

decisions:
  required_fields:
    - context
    - options_considered
    - decision
    - reasoning
    - date
    - revoked_if
  optional_fields:
    - related_decisions
    - evidence

queries:
  required_fields:
    - question
    - answer
    - sources
    - first_asked
    - ask_count
  optional_fields:
    - last_asked
```

```yaml
# config/lint_rules.yaml
rules:
  contradictions:
    enabled: true
    auto_fix: false
    severity: high
  
  orphan_pages:
    enabled: true
    auto_fix: true
    severity: medium
  
  broken_links:
    enabled: true
    auto_fix: true
    severity: high
  
  missing_entities:
    enabled: true
    auto_fix: false
    severity: low
    threshold: 3  # 被提及3次以上才标记
  
  outdated_decisions:
    enabled: true
    auto_fix: false
    severity: high
```

### CLI 集成命令
```bash
dino wiki ingest <url>      # 摄入素材
dino wiki query <question>   # 查询
dino wiki lint               # 体检
dino wiki status            # 状态
dino wiki stats             # 统计
```

## 参考资源

本技能的设计理念来自以下项目：
- **Karpathy LLM Wiki**：76 行原始想法，两步 CoT 的灵感来源
- **Olmsted**：LLM Wiki 桌面应用，知识图谱可视化、向量检索
- **Logseq**：双向链接、outliner、社区检测
- **Roam Research**：Block-level references、Backlinks、Daily notes
- **Anytype**：Relations & links、Sets
- **Memex 相关项目**：个人知识管理、知识图谱

## Companion files

- `references/llm-wiki-core-operations.md` — reference documentation
- `references/llm-wiki-schema-reference.md` — reference documentation
- `references/llm-wiki-file-structure.md` — reference documentation