# LLM Wiki 文件结构详解

本文档详细说明 LLM Wiki 系统的三层文件夹结构设计理念和使用规则。

## 整体结构

```
dinox-wiki/
├── raw/                    # 原始素材柜（人类投喂）
├── wiki/                   # AI 蒸馏知识（AI 全权拥有）
├── system/                 # 系统层（元数据）
└── config/                 # 配置文件
```

---

## 第一层：raw/ - 原始素材柜

**用途**：存放未经处理的原始素材，作为真相源（source of truth）。

**设计理念**：
- 人类负责投喂素材到这里
- AI 只读不写
- 保持原始内容不变
- 按来源分类组织

**目录结构**：
```
raw/
├── articles/          # 文章
│   ├── 2024-01-15-article-title.md
│   └── ...
├── tweets/            # 推文
│   ├── 2024-01-15-tweet-123.md
│   └── ...
├── docs/              # 文档
│   ├── project-spec.md
│   └── ...
├── videos/            # 视频（存元数据+转录）
├── podcasts/          # 播客（存元数据+转录）
└── conversations/     # 对话记录
```

**文件命名规范**：
- 格式：`YYYY-MM-DD-descriptive-name.md`
- 示例：`2024-01-15-karpathy-llm-wiki-gist.md`

---

## 第二层：wiki/ - AI 蒸馏知识

**用途**：存放 AI 从原始素材中提取和组织的结构化知识。

**设计理念**：
- AI 全权拥有，人类不直接编辑
- 所有内容都可追溯到 raw/ 中的原始素材
- 使用 wikilinks 建立知识图谱
- 每个子目录有独立的 _schema.md 定义结构

**目录结构**：
```
wiki/
├── entities/          # 实体页（人物/概念/项目/组织/技术）
│   ├── _schema.md    # 实体页 schema 定义
│   ├── person-karpathy.md
│   ├── concept-llm-wiki.md
│   └── ...
│
├── decisions/         # 决策记录
│   ├── _schema.md    # 决策页 schema 定义
│   ├── 001-choose-tech-stack.md
│   └── ...
│
├── comparisons/       # 对比页
│   ├── _schema.md
│   ├── roam-vs-logseq.md
│   └── ...
│
├── queries/           # 高频问答归档
│   ├── _schema.md
│   ├── how-to-implement-wikilinks.md
│   └── ...
│
└── summaries/         # 素材摘要
    ├── _schema.md
    ├── article-karpathy-llm-wiki.md
    └── ...
```

**子目录说明**：

### entities/ - 实体页
存放值得独立记录的实体：
- **人物**：重要的人物、作者、研究者
- **概念**：核心概念、理论、方法论
- **项目**：软件项目、产品、工具
- **组织**：公司、团队、社区
- **技术**：编程语言、框架、协议

### decisions/ - 决策记录
记录重要的决策过程：
- 背景和动机
- 考虑过的选项
- 最终决定和理由
- 推翻条件

### comparisons/ - 对比页
对比两个或多个实体：
- 技术选型对比
- 方案对比
- 工具对比

### queries/ - 高频问答归档
归档被多次询问的问题：
- 问题原文
- 综合答案
- 答案来源
- 提问次数和时间

### summaries/ - 素材摘要
每个 raw/ 素材的结构化摘要：
- 核心内容提取
- 关键要点列表
- 提及的实体
- 与现有知识的连接

---

## 第三层：system/ - 系统层

**用途**：存放系统元数据和全局视图。

**设计理念**：
- 提供 wiki 的全局视图
- 自动维护，不需要人工编辑
- 支撑其他操作（Query 导航、Lint 检查等）

**文件说明**：

### index.md - 全局索引
**内容**：
- 按类别列出所有 wiki 页面
- 每个页面包含简短描述
- 提供快速导航

**更新时机**：每次 Ingest 后自动刷新

**示例结构**：
```markdown
# Wiki 索引

最后更新：2024-01-15 14:30

## 实体 (15)
- [[person-karpathy]] - Andrej Karpathy, AI 研究者
- [[concept-llm-wiki]] - LLM Wiki 概念
...

## 决策 (3)
- [[decision-001]] - 选择技术栈
...

## 对比 (2)
- [[comparison-roam-vs-logseq]] - Roam Research vs Logseq
...
```

### log.md - 时间线日志
**内容**：
- 记录所有 wiki 操作的时间线
- 包括 Ingest、Query、Lint 操作
- 提供审计追踪

**格式**：
```markdown
# Wiki 时间线

## 2024-01-15
- I: 14:30 摄入 [article-karpathy-llm-wiki], 更新了 [entities/concept-llm-wiki.md, summaries/article-karpathy-llm-wiki.md]
- Q: 15:45 查询 "如何实现 wikilinks？", 命中 [entities/concept-wikilinks.md, decisions/decision-002.md]
- L: 16:00 体检, 发现 2 个孤立页面, 1 个矛盾
```

### purpose.md - 使命宣言
**内容**：
- 这个 wiki 的目的和范围
- 收录标准
- 维护原则

**示例**：
```markdown
# Dinox Wiki 使命宣言

## 目的
这是一个关于 [主题] 的个人知识库，用于：
- 收集和组织相关知识
- 追踪决策过程
- 建立概念之间的联系

## 收录标准
- 与 [主题] 直接相关的内容
- 有实际参考价值的信息
- 可追溯到可信来源

## 维护原则
- 所有知识必须可追溯到原始素材
- 保持客观中立
- 及时更新过时信息
```

### _schema.md - 全局 Schema 定义
**内容**：
- 定义 wikilink 格式
- 定义通用字段
- 定义文件命名规范

---

## 第四层：config/ - 配置文件

**用途**：存放系统配置和 prompt 模板。

**文件说明**：

### schema.yaml
定义所有页面类型的 schema：
```yaml
entity:
  fields:
    name: { type: string, required: true }
    type: { type: enum, values: [person, concept, project] }
    ...

decision:
  fields:
    title: { type: string, required: true }
    ...
```

### lint_rules.yaml
定义 Lint 检查规则：
```yaml
rules:
  contradictions:
    enabled: true
    severity: high
    auto_fix: false
  
  orphan_pages:
    enabled: true
    severity: medium
    auto_fix: true
```

### prompts/
存放各操作的 prompt 模板：
```
prompts/
├── analyze.md          # Ingest Step 1
├── generate.md         # Ingest Step 2
├── query_navigate.md   # Query Phase 1
├── query_synthesize.md # Query Phase 3
└── lint_check.md       # Lint 检查
```

---

## 设计理念总结

### 1. 关注点分离
- `raw/`：原始真相
- `wiki/`：结构化知识
- `system/`：元数据和全局视图
- `config/`：系统配置

### 2. 单一职责
- 人类负责投喂 `raw/`
- AI 负责维护 `wiki/` 和 `system/`
- 配置文件控制行为

### 3. 可追溯性
- 所有 wiki 内容都引用 raw/ 来源
- 使用 [[cite]] 标记引用
- log.md 记录所有操作

### 4. 可扩展性
- 使用 _schema.md 定义结构
- 配置文件控制行为
- Prompt 模板可定制
