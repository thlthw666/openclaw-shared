---
name: llm-wiki
description: Karpathy LLM Wiki pattern for OpenClaw — compile raw sources into a structured, self-maintaining wiki. Triggers when: (1) user says "ingest" or "clip" or "add to wiki"; (2) user says "compile" or "build wiki" or "update wiki"; (3) user asks a question that could be answered from previously ingested knowledge; (4) user says "query wiki" or "search wiki"; (5) user says "lint wiki" or "check wiki". Not for: general web search, document editing, or knowledge queries against non-wiki sources.
metadata:
  clawdbot:
    emoji: 📚
    requires:
      commands:
        - python3
---

# LLM Wiki

基于 [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) 模式：原始文档是源码，wiki 是编译后的二进制。编译一次，查询多次，知识复合增长。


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
Raw Sources → [LLM Compile] → Wiki (结构化MD)
                                    ↓
                              Obsidian 浏览
                                    ↓
                              User Query
```

**编译时多花功夫，查询时效果才好。** 不是 RAG 式的实时检索，而是预编译 + 增量更新。

## 目录结构

```
/root/.openclaw/llm-wiki/
├── raw/                    # 收件箱：原始文档
│   └── YYYY-MM-DD-{source}.md
├── wiki/                   # LLM 编译后的 wiki
│   ├── sources/            # 每篇来源的摘要页
│   │   └── {slug}.md
│   ├── entities/           # 人物/机构/产品
│   │   └── {entity-type}/{name}.md
│   ├── concepts/           # 概念/框架/理论
│   │   └── {concept}.md
│   ├── synthesis/          # 跨文档综合分析
│   │   └── {theme}.md
│   ├── index.md            # 总索引（自动维护）
│   └── log.md              # 操作日志
└── output/                 # 生成报告
```

## 四个核心命令

### 1. Ingest（收录）

将原始文档放入 `raw/`，打时间戳。

**输入**：URL / 文本 / 文件路径
**动作**：
- 有 URL → `web_fetch` 获取内容，保存到 `raw/YYYY-MM-DD-{slug}.md`
- 有文本 → 直接写入
- 有文件 → 读取并复制到 `raw/`

**输出**：确认写入，告知文件路径。

---

### 2. Compile（编译）

读取 `raw/` 中未编译的文件，生成 wiki 页面。

**触发**：用户说 "compile" 或 "build wiki" 或 "ingest 完成，开始编译"
**动作**：对 `raw/` 中每份新文档：

1. 读取文档内容
2. 调用 LLM 生成：
   - `wiki/sources/{slug}.md` — 来源摘要 + 关键洞察
   - `wiki/entities/` — 文中提到的人物/机构/产品
   - `wiki/concepts/` — 核心概念/框架
   - `wiki/synthesis/` — 跨概念综合
3. 更新 `wiki/index.md` 添加索引
4. 在相关概念页添加 `[[双向链接]]`
5. 追加到 `wiki/log.md`
6. 删除或标记 `raw/` 中的已编译文件

**LLM 编译 Prompt**（见 `references/compile-prompt.md`）

---

### 3. Query（查询）

语义搜索 wiki，回答问题。

**触发**：用户问知识相关问题，且 wiki 中已有相关内容
**动作**：
1. 搜索 `wiki/` 下相关页面（标题 + 内容关键词）
2. 读取最相关的 3-5 个页面
3. 结合上下文回答
4. 注明引用来源 `[[页面名]]`

**原则**：
- 优先查 wiki，再查实时网络
- wiki 中没有明确答案时，明确告知

---

### 4. Lint（体检）

检查 wiki 健康度。

**触发**：用户说 "lint" 或 "check wiki"
**动作**：
1. 扫描 `wiki/**/*.md` 查找断链 `[[不存在的页面]]`
2. 检查 `index.md` 与实际页面是否一致
3. 报告问题，提供修复建议

---

## 编译 Prompt 模板

完整 prompt 见 `references/compile-prompt.md`。核心逻辑：

```
你是知识库管理员。读取 {source_file}，然后：

1. 摘要：在 wiki/sources/ 创建摘要页
   - 文件名：基于来源 slug
   - 内容：关键事实、核心洞察、重要引用

2. 实体：在 wiki/entities/{type}/ 提取
   - type = people / organizations / products / tools
   - 每个实体独立页面，包含基本信息 + 与本文档关系

3. 概念：在 wiki/concepts/ 创建
   - 核心概念、框架、理论
   - 包含定义 + 在文档中的呈现 + 与其他概念链接

4. 综合：在 wiki/synthesis/ 分析
   - 跨文档主题
   - 对比、矛盾、模式识别

5. 索引：更新 wiki/index.md
   - 添加新页面到对应分类

6. 链接：在相关概念页添加 [[wikilink]]
```

## Obsidian 集成

1. 在 Obsidian 中「打开文件夹作为 vault」，选择 `/root/.openclaw/llm-wiki/`
2. 开启「使用 wiki 链接」和「显示 backlinks」
3. 用图谱视图浏览 `wiki/` 目录结构
4. `raw/` 可设为忽略，不影响图谱

## 约束

- 每次编译完成后，运行 `/neat`（neat-freak）同步文档
- wiki 页面用中文标题，英文概念可保留英文
- 引用格式：`> 来源：[[sources/页面名]]`


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.