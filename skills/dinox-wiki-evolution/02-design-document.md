# Dinox LLM Wiki - 系统设计文档

**版本**: v1.0
**创建时间**: 2026-05-06
**基于调研**: WO-1 调研报告

---

## 一、设计目标

### 1.1 核心目标
将 Dinox Wiki 从"表层卡片存储"演进为"完整的 LLM Wiki 系统"，实现：
- **AI 全自动维护**：LLM 负责所有写、维护、交叉引用工作
- **知识复利**：每次操作都在织网，知识持续积累
- **决策链路记录**：不只是答案，而是答案背后的推理过程

### 1.2 对标项目
- **Karpathy LLM Wiki**：基础范式（三层架构 + 三大操作）
- **nashsu/llm_wiki**：最完整实现（两步 CoT + 知识图谱 + 洞察）

---

## 二、文件夹结构

### 2.1 顶级结构
```
dinox-wiki/
├── raw/                        # 原始素材柜（不可变）
│   ├── articles/              # 文章
│   │   └── YYYY-MM-DD/       # 按日期归档
│   ├── tweets/                # 推文
│   ├── docs/                  # 文档
│   ├── meeting_notes/         # 会议记录
│   └── _registry.md          # raw 文件注册表
│
├── wiki/                       # AI 全权拥有的蒸馏知识
│   ├── entities/             # 实体页
│   │   ├── _schema.md       # 实体 schema
│   │   ├── concepts/        # 概念
│   │   ├── people/          # 人物
│   │   ├── projects/        # 项目
│   │   └── tools/           # 工具
│   ├── decisions/            # 决策记录
│   │   └── _schema.md       # 决策 schema
│   ├── comparisons/          # 对比页
│   ├── queries/              # 高频问答归档
│   │   └── _schema.md       # 查询 schema
│   ├── summaries/            # 素材摘要
│   │   └── _schema.md       # 摘要 schema
│   └── _registry.md         # wiki 页面注册表
│
├── system/                     # 系统层
│   ├── index.md             # 全局索引（每次 ingest 自动刷新）
│   ├── log.md               # 时间线日志
│   ├── purpose.md           # 使命宣言
│   └── _schema.md           # 全局 schema
│
└── config/                     # 配置
    ├── schema.yaml           # schema 配置
    ├── lint_rules.yaml      # Lint 规则
    └── prompts/             # Prompt 模板
        ├── analyze.md       # Step 1 分析
        ├── generate.md      # Step 2 生成
        ├── query.md         # 查询合成
        └── lint.md          # Lint 检查
```

### 2.2 Dinox Box 映射
Dinox 的多 box 机制映射到 LLM Wiki：
- **正式库**（六代理共享知识库）→ `wiki/` 下的所有页面
- **待审库** → `wiki/pending/` 临时页面
- **raw/** → 不在 Dinox 中，存储在本地文件系统

---

## 三、Schema 定义

### 3.1 entities/_schema.md（实体页模板）
```markdown
---
type: entity
entity_type: concept|person|project|tool
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: [raw_article_id, ...]
tags: [tag1, tag2, ...]
connections: [entity_id, ...]
---

# {实体名称}

## 定义
{一句话定义}

## 关键属性
{关键属性列表}

## 相关实体
{相关实体及关系}

## 来源
{证据和引用}

## 最后更新时间
{YYYY-MM-DD}
```

### 3.2 decisions/_schema.md（决策页模板）
```markdown
---
type: decision
created: YYYY-MM-DD
updated: YYYY-MM-DD
status: active|revoked|superseded
revoked_if: {撤销条件}
sources: [raw_article_id, ...]
related_decisions: [decision_id, ...]
---

# {决策标题}

## 背景
{决策背景}

## 考虑过的选项
1. {选项1}
   - 优点: xxx
   - 缺点: xxx
2. {选项2}
   - 优点: xxx
   - 缺点: xxx

## 最终决定
{决定内容}

## 决策理由
{决策理由}

## 证据
{支持证据 [[cite]]

## 撤销条件
{在什么条件下会被推翻}

## 相关决策
{相关决策列表}

## 最后更新时间
{YYYY-MM-DD}
```

### 3.3 queries/_schema.md（查询页模板）
```markdown
---
type: query
created: YYYY-MM-DD
updated: YYYY-MM-DD
ask_count: N
first_asked: YYYY-MM-DD
last_asked: YYYY-MM-DD
sources: [entity_id, ...]
---

# Q: {问题原文}

## 最终答案
{综合后的答案}

## 答案来源
{来源列表 [[cite]]}

## 回答历史
| 日期 | 答案 | 来源 |
|------|------|------|
| YYYY-MM-DD | xxx | [[source]] |

## 提问次数
{ask_count}

## 最后更新时间
{YYYY-MM-DD}
```

### 3.4 system/purpose.md（使命宣言）
```markdown
# Dinox LLM Wiki 使命宣言

## 这个 Wiki 的目的
{描述这个 wiki 为什么存在}

## 关键问题
1. {问题1}
2. {问题2}
3. {问题3}

## 研究范围
- {范围1}
- {范围2}

## 演进论点
{关于这个领域的主要观点和假设}

## 禁忌（不做什么）
- {禁忌1}
- {禁忌2}
```

---

## 四、核心操作设计

### 4.1 Ingest（摄入）- 两步 CoT

```
原始素材
    ↓
┌─────────────────────────┐
│  Step 1: Analyze        │
│  - 提取关键实体          │
│  - 识别与现有 wiki 连接  │
│  - 发现矛盾点            │
│  - 给出结构建议          │
│  - 影响分析：哪些页需更新 │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│  Step 2: Generate       │
│  - 创建/更新实体页       │
│  - 建立 wikilinks        │
│  - 更新 index.md         │
│  - 追加 log.md          │
└─────────────────────────┘
    ↓
wiki 更新完成
```

#### Step 1: Analyze Prompt
```
你是一个知识管理专家。分析以下素材，提取关键信息。

素材内容:
{raw_content}

当前 Wiki 状态:
- 已有实体: {existing_entities}
- 已有决策: {existing_decisions}
- 已有摘要: {existing_summaries}

请分析并返回:
1. key_entities: 关键实体列表（名称、类型、定义）
2. connections: 与现有 wiki 的连接点
3. contradictions: 发现的矛盾点（与现有内容冲突的地方）
4. structure_suggestions: Wiki 结构建议（是否需要新建页面）
5. affected_pages: 需要更新的页面列表（影响分析）
6. summary: 素材摘要（一段话）

返回 JSON 格式。
```

#### Step 2: Generate Prompt
```
基于分析结果，生成/更新 Wiki 页面。

分析结果:
{analysis_result}

原始素材:
{raw_content}

请生成:
1. new_pages: 需要创建的页面内容（Markdown 格式）
2. pages_to_update: 需要更新的现有页面及更新内容
3. wikilinks: 需要建立的链接关系
4. index_entries: 需要添加到 index.md 的条目
5. log_entry: 需要追加到 log.md 的日志

返回 JSON 格式。
```

### 4.2 Query（查询）- 多相位

```
用户问题
    ↓
┌─────────────────────────┐
│  Phase 1: Navigate      │
│  - 读取 index.md        │
│  - 确定查询方向          │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│  Phase 2: Retrieve      │
│  - 关键词搜索            │
│  - wikilinks 图谱遍历    │
│  - 读取相关页面          │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│  Phase 3: Synthesize    │
│  - LLM 合成答案          │
│  - 标记 [[cite]] 来源    │
│  - 判断是否归档为 query  │
└─────────────────────────┘
    ↓
答案 + 来源
```

#### Query Synthesize Prompt
```
基于以下检索到的内容，回答用户问题。

用户问题: {question}

检索到的内容:
{retrieved_content}

请回答:
1. answer: 答案（带 [[cite]] 引用来源）
2. confidence: 置信度（high/medium/low）
3. should_archive: 是否应该归档为 queries/ 页（yes/no）
4. related_questions: 用户可能关心的相关问题

返回 JSON 格式。
```

### 4.3 Lint（质检）- 常态化

```
检查项:
├── 矛盾检测
│   └── 同一概念在不同页面的说法是否一致
├── 孤立页面检测
│   └── 没有任何链接指向的页面
├── 孤儿链接检测
│   └── 指向不存在的页面的链接
├── 缺失实体检测
│   └── 被频繁提及但没有独立页的概念
└── 过时检测
    └── 决策页是否被新信息推翻

输出:
├── auto_fix: 能自动修复的问题
└── human_review: 需要人工判断的问题
```

#### Lint Check Prompt
```
对 Wiki 进行健康检查。

当前 Wiki 状态:
- 实体: {entities}
- 决策: {decisions}
- 摘要: {summaries}

检查项:
1. 矛盾检测: 同一概念在不同页面的说法是否一致
2. 孤立页面: 没有任何链接指向的页面
3. 孤儿链接: 指向不存在的页面的链接
4. 缺失实体: 被频繁提及但没有独立页的概念
5. 过时决策: 被新信息推翻的决策

返回:
1. contradictions: 矛盾列表
2. orphaned_pages: 孤立页面列表
3. broken_links: 孤儿链接列表
4. missing_entities: 缺失实体列表
5. outdated_decisions: 过时决策列表
6. auto_fix: 能自动修复的问题及方法
7. human_review: 需要人工判断的问题

返回 JSON 格式。
```

---

## 五、特殊文件机制

### 5.1 index.md（全局索引）
```markdown
# Dinox LLM Wiki 索引

## 实体
### 概念
- [[entity:xxx]] - {一句话定义}

### 人物
- [[entity:xxx]] - {一句话定义}

### 项目
- [[entity:xxx]] - {一句话定义}

### 工具
- [[entity:xxx]] - {一句话定义}

## 决策
- [[decision:xxx]] - {决策标题} ({date})

## 查询
- [[query:xxx]] - {问题摘要} (asked {count} times)

## 摘要
- [[summary:xxx]] - {素材标题} ({date})

---
最后更新: {timestamp}
```

### 5.2 log.md（时间线日志）
```markdown
# Dinox LLM Wiki 时间线

## 格式
- Ingest: I: {timestamp} | {raw_title} | {action} | {affected_pages}
- Query: Q: {timestamp} | {question} | {hit_pages} | {archived}
- Lint: L: {timestamp} | {check_type} | {issues_found} | {auto_fixed}

## 最近操作
I: 2026-05-06 22:00 | 增量计算文章 | Created 3 pages | [entity:inc_calc, entity:coco, decision:caching]
Q: 2026-05-06 21:00 | 如何实现增量计算 | Hit 5 pages | Archived
L: 2026-05-06 20:00 | contradiction_check | Found 0 | 0 auto-fixed
```

---

## 六、Dinox CLI 集成设计

### 6.1 命令设计
```bash
# 摄入素材
dino wiki ingest <url_or_path>
dino wiki ingest <url_or_path> --raw-type article|tweet|doc|meeting
dino wiki ingest <url_or_path> --dry-run  # 预览不执行

# 查询
dino wiki query "<question>"
dino wiki query "<question>" --max-results 5
dino wiki query "<question>" --archive  # 强制归档

# 体检
dino wiki lint
dino wiki lint --auto-fix  # 自动修复
dino wiki lint --check-type contradiction|orphan|broken|missing|outdated

# 状态
dino wiki status
dino wiki stats
dino wiki index  # 重建索引

# 维护
dino wiki log           # 查看日志
dino wiki log --filter ingest|query|lint
dino wiki export        # 导出全部数据
```

### 6.2 实现位置
- CLI 命令集成到 `dino` 主程序
- 核心逻辑在 `~/.openclaw/scripts/dinox_llm_wiki/`

---

## 七、与现有 Dinox 的集成

### 7.1 数据流
```
raw/ (本地文件系统)
    ↓ ingest
wiki/ (Dinox 正式库)
    ↓ query
Dinox CLI API
    ↓
用户查询
```

### 7.2 页面创建
- 使用 `dino note create --boxes <box_id>` 创建 wiki 页面
- 页面内容为 Markdown 格式
- 页面标题对应实体/决策/查询名称

### 7.3 Box 结构
- 正式库 box: 存储所有已确认的 wiki 页面
- 待审库 box: 存储待人工确认的页面

---

## 八、实现优先级

### P0（核心功能）
1. ✅ 文件夹结构创建
2. ✅ Schema 模板
3. ✅ ingest.py（两步 CoT）
4. ✅ query.py（多相位）
5. ✅ lint.py（体检）
6. ✅ index.md 自动刷新
7. ✅ log.md 自动维护

### P1（增强功能）
1. ⬜ 双向链接自动维护（cross_ref.py）
2. ⬜ decisions/ queries/ 归档机制
3. ⬜ CLI 完整集成
4. ⬜ 完整测试

### P2（高级功能）
1. ⬜ 知识图谱可视化
2. ⬜ 向量检索增强
3. ⬜ Deep Research
4. ⬜ Louvain 社区检测

---

## 九、核心脚本清单

| 脚本 | 功能 | 优先级 |
|------|------|--------|
| `ingest.py` | 两步 CoT Ingest | P0 |
| `query.py` | 多相位 Query | P0 |
| `lint.py` | Lint 体检 | P0 |
| `maintain_index.py` | index.md 刷新 | P0 |
| `maintain_log.py` | log.md 维护 | P0 |
| `cross_ref.py` | 交叉引用维护 | P1 |
| `archive_decisions.py` | decisions/ 归档 | P1 |
| `archive_queries.py` | queries/ 归档 | P1 |

---

## 十、测试计划

### 10.1 Ingest 测试
1. 摄入一篇公众号文章 → 验证实体创建、wikilinks 建立
2. 摄入重复素材 → 验证更新而非创建
3. 摄入矛盾内容 → 验证矛盾检测

### 10.2 Query 测试
1. 简单问题 → 验证能找到相关页面
2. 跨领域问题 → 验证多页面综合
3. 高频问题 → 验证归档机制

### 10.3 Lint 测试
1. 正常状态 → 验证无问题报告
2. 孤立页面 → 验证能检测到
3. 矛盾内容 → 验证能检测到

---

**设计完成时间**: 2026-05-06
**基于调研**: WO-1 调研报告（Karpathy + nashsu/llm_wiki + Logseq + Roam）
