---
description: 完整 LLM Wiki 实现 — 基于 nashsu/llm_wiki 3300+ Stars 项目，移植 Karpathy LLM Wiki
  理念。触发场景：(1) 用户说 ingest/clip/收集文档到 wiki；(2) 用户说 compile/build/编译 wiki；(3) 用户说 query/搜索
  wiki；(4) 用户说 lint/check/体检 wiki；(5) 用户说 gap/缺口/发现知识漏洞；(6) 用户说 research/深研/补充知识；(7)
  用户说 insight/洞察/发现意外关联。核心功能：两步链式处理（先分析后生成）、四信号知识图谱、Louvain 社区发现、知识缺口检测、增量缓存、purpose
  约束。
metadata: {}
name: llm-wiki-full
---



# LLM Wiki Full — OpenClaw Skill 实现

基于 [nashsu/llm_wiki](https://github.com/nashsu/llm_wiki)（3300+ Stars）完整移植。


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 核心理念

```
原始文档 → [LLM 分析] → [LLM 生成] → Wiki 页面
                                    ↓
                              Obsidian 浏览
                                    ↓
                              用户查询
```

**不是 RAG**（每次查询重新检索），而是**预编译 + 增量更新**。

## 目录结构

```
llm-wiki/
├── raw/                          # 原始文档入口（不可变）
│   └── YYYY-MM-DD-{slug}.md
├── wiki/                         # LLM 生成的 wiki
│   ├── sources/                 # 每篇来源摘要
│   │   └── {slug}.md
│   ├── entities/                 # 实体
│   │   ├── people/{name}.md
│   │   ├── organizations/{name}.md
│   │   ├── products/{name}.md
│   │   └── tools/{name}.md
│   ├── concepts/                 # 概念/框架
│   │   └── {concept}.md
│   ├── synthesis/               # 跨文档综合
│   │   └── {theme}.md
│   ├── index.md                 # 总索引
│   └── log.md                   # 操作日志
├── purpose.md                   # 定位约束配置
├── schema.md                    # Wiki 页面规范
└── output/                      # 生成报告
```

---

## 四个核心操作

### 1. Ingest（收录）

**触发词**：ingest / clip / 收集 / 放入 wiki

**流程**：
```
1. 接收 URL/文本/文件
2. 下载或读取内容 → 保存到 raw/{date}-{slug}.md
3. 触发 Compile
```

**命令**：
```bash
# URL
python3 scripts/ingest.py --url "https://..." --project /path/to/llm-wiki

# 文件
python3 scripts/ingest.py --file /path/to/doc.md --project /path/to/llm-wiki
```

---

### 2. Compile（编译）— 两步链式处理

**触发词**：compile / build / 编译 / 生成 wiki

#### Step 1: 分析（Analyze）

读取 `raw/` 中的新文档，输出结构化分析报告：

```
输入：源文档内容
输出：
  - 核心实体列表（people/organizations/products/tools）
  - 核心概念列表
  - 关键观点
  - 与已有知识库的关联点
  - 矛盾点/存疑点
  - 知识缺口
```

**分析 Prompt**（见 `references/analyze-prompt.md`）

#### Step 2: 生成（Generate）

依托分析结果，批量生成 wiki 页面：

```
输入：分析报告 + Step 1 输出
输出：10-15 个 wiki 页面文件
  - wiki/sources/{slug}.md（摘要页）
  - wiki/entities/{type}/{name}.md（实体页）
  - wiki/concepts/{concept}.md（概念页）
  - wiki/synthesis/{theme}.md（综合分析）
  - 更新 wiki/index.md
  - 追加 wiki/log.md
```

**生成 Prompt**（见 `references/generate-prompt.md`）

---

### 3. Query（查询）

**触发词**：query / 搜索 wiki / 问知识库

**流程**：
```
1. 搜索 wiki/ 下相关页面（关键词 + 可选向量检索）
2. 读取最相关的 3-5 个页面
3. 结合上下文回答
4. 注明引用来源 [[页面名]]
```

**命令**：
```bash
python3 scripts/query.py --project /path/to/llm-wiki --question "什么是 LLM Wiki"
```

---

### 4. Lint（体检）

**触发词**：lint / check / 体检 / 检查 wiki

#### 结构体检（自动）

```bash
python3 scripts/lint.py --project /path/to/llm-wiki --mode structural
```

检查项：
- 孤儿页面（无入站链接）
- 断链 `[[不存在的页面]]`
- 无出站链接的页面

#### 语义体检（LLM）

```bash
python3 scripts/lint.py --project /path/to/llm-wiki --mode semantic
```

检查项：
- 矛盾信息（两页面说法冲突）
- 过时内容
- 缺失页面（被引用但无专页）
- 建议补充

---

### 5. Gap Detection（缺口检测）

**触发词**：gap / 缺口 / 知识漏洞 / 发现盲区

```bash
python3 scripts/gap-detection.py --project /path/to/llm-wiki
```

输出：
- **孤立节点**：degree ≤ 1 的零散页面
- **稀疏社区**：内聚性 < 0.15 的知识集群
- **桥接节点**：连接 ≥ 3 个社区的关键页面

---

### 6. Research（深度研究）

**触发词**：research / 深研 / 补充知识

当 Gap Detection 发现缺口时，自动触发：

```
1. 根据缺口生成搜索词
2. Tavily 全网检索
3. 筛选权威资料
4. Ingest 新文档
5. Compile 补充缺口
6. 更新关联页面的双向链接
```

---

## 配置：purpose.md

```markdown
# purpose.md — 知识库定位约束

## 研究方向
AI Agent 架构、知识管理、LLM 工程实践

## 核心目标
构建可进化的个人知识系统，支持跨领域关联发现

## 研究边界
- 聚焦：AI/LLM 相关技术实践
- 排除：不涉及硬件嵌入式开发
- 语言：中文为主，英文技术术语保留
```

---

## 配置：schema.md

```markdown
# schema.md — Wiki 页面规范

##  обязательные поля frontmatter
---
title: {页面标题}
type: {source/entity/concept/synthesis}
tags: [{相关标签}]
mentioned_in: [[sources/来源slug]]
date: {YYYY-MM-DD}
---

## 实体页格式（entities/）
---
title: {实体名}
type: {people/organization/product/tool}
mentioned_in: [[../sources/slug]]
aliases: [{别名}]
---
## 关键事实
## 在本文档中的角色
## 相关实体

## 概念页格式（concepts/）
---
title: {概念名}
category: {framework/theory/methodology/event/trend}
mentioned_in: [[../sources/slug]]
---
## 定义
## 核心要素
## 与其他概念的关系
```

---

## 增量缓存机制

```bash
# SHA256 文件哈希
# raw/ 文档无变化 → 自动跳过编译
# 只重新处理新增/修改的文档
python3 scripts/ingest.py --project /path/to/llm-wiki --incremental
```

---

## Obsidian 集成

1. Obsidian 打开文件夹 → 选择 `llm-wiki/` 目录
2. 开启：使用 wiki 链接、显示 backlinks
3. 图谱视图浏览 `wiki/` 目录
4. `raw/` 可设为隐藏（不在图谱显示）

---

## 与 OpenClaw Skill 生态的关系

| 已有 Skill | 关系 |
|------------|------|
| `llm-wiki`（旧版） | 被本 skill 替代 |
| `brain-maintenance` | Brain 层记忆管理，本 skill 管 wiki 层知识 |
| `wechat-reader` | 提供 ingest 原材料 |
| `neat-freak` | 编译完成后触发文档同步 |


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.