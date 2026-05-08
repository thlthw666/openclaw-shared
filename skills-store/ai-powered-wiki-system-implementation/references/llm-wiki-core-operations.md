# LLM Wiki 核心操作详解

本文档详细说明 LLM Wiki 系统的四个核心操作的实现细节。

## 1. Ingest（摄入）- 两步 CoT

### Step 1: Analyze（分析）

**输入**：
```python
{
  "raw_content": "原始素材内容",
  "current_wiki_state": {
    "index": "index.md 内容",
    "related_pages": ["相关页面内容"]
  }
}
```

**输出**：
```python
{
  "key_entities": ["实体1", "实体2"],
  "connections": ["与页面A相关", "与页面B矛盾"],
  "contradictions": ["矛盾点描述"],
  "structure_suggestions": ["建议创建对比页"],
  "affected_pages": ["page1.md", "page2.md"]
}
```

**设计理由**：分析步骤强制 LLM 先理解上下文，避免直接生成时遗漏现有知识的关联。

### Step 2: Generate（生成）

**输入**：
```python
{
  "analysis": "第一步的分析结果",
  "raw_content": "原始素材"
}
```

**输出**：
```python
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

**设计理由**：基于分析结果生成内容，确保新知识与现有结构一致。

---

## 2. Query（查询）- 三相位

### Phase 1: Navigate（导航）

```python
def navigate(question, index):
    """
    读取 index.md，了解 wiki 结构
    确定查询方向：需要查哪些类别的页面
    
    返回候选页面列表
    """
    # 分析问题类型
    # 返回候选页面列表
    return ["entities/concept-x.md", "decisions/decision-y.md"]
```

### Phase 2: Retrieve（检索）

```python
def retrieve(candidate_pages):
    """
    关键词搜索
    wikilinks 图谱遍历
    读取相关页面
    """
    # 读取页面内容
    # 跟随 wikilinks 扩展
    return {
        "pages": {"page1.md": "内容", "page2.md": "内容"},
        "links": [{"from": "page1", "to": "page2"}]
    }
```

### Phase 3: Synthesize（合成）

```python
def synthesize(question, retrieved_content):
    """
    LLM 基于检索内容生成答案
    标记答案来源（[[cite]]）
    判断是否需要归档为新的 queries/ 页
    """
    answer = llm_generate(question, retrieved_content)
    sources = extract_citations(answer)
    
    # 如果是高频问题，归档
    if should_archive(question):
        create_query_page(question, answer, sources)
    
    return answer
```

**设计理由**：导航减少无关检索，检索提供证据，合成确保答案可追溯。

---

## 3. Lint（质检）- 常态化

### 检查项配置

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
        "auto_fix": True,   # 可以自动创建实体页
        "severity": "medium"
    },
    "outdated_decisions": {
        "description": "决策页是否被新信息推翻",
        "auto_fix": False,  # 需要人工判断
        "severity": "high"
    }
}
```

### 输出格式

```python
{
    "auto_fixed": [
        {"issue": "orphan_pages", "page": "page1.md", "action": "添加到 index"}
    ],
    "manual_review": [
        {"issue": "contradictions", "pages": ["page1.md", "page2.md"], "description": "矛盾描述"}
    ]
}
```

---

## 4. 特殊文件维护

### index.md 自动刷新

**触发时机**：每次 Ingest 后

**内容结构**：
```markdown
# Wiki 索引

## 实体 (Entities)
- [[concept-x]] - 概念X的简短描述
- [[person-y]] - 人物Y的简短描述

## 决策 (Decisions)
- [[decision-001]] - 决策标题

## 对比 (Comparisons)
- [[comparison-a-vs-b]] - A vs B 对比

## 查询归档 (Queries)
- [[query-how-to-x]] - 如何做X？
```

### log.md 时间线

**格式**：
```markdown
# Wiki 时间线

## 2024-01-15
- I: 14:30 摄入 [article-123], 更新了 [entities/concept-x.md, summaries/article-123.md]
- Q: 15:45 查询 "如何实现X？", 命中 [entities/concept-x.md, decisions/decision-001.md]
- L: 16:00 体检, 发现 2 个孤立页面, 1 个矛盾

## 2024-01-14
...
```

**日志类型**：
- `I:` - Ingest 操作
- `Q:` - Query 操作
- `L:` - Lint 操作
