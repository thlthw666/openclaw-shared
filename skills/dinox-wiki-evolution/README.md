# Dinox LLM Wiki - 完整实现

基于 Karpathy LLM Wiki 理念 + nashsu/llm_wiki 实现的 Dinox Wiki 升级版本。

## 核心功能

### 1. 两步 CoT Ingest（摄入）
```bash
python3 cli.py ingest <url_or_path> --type article
python3 cli.py ingest <url_or_path> --dry-run  # 预览
```

### 2. 多相位 Query（查询）
```bash
python3 cli.py query "什么是增量计算" --max-results 5
python3 cli.py query "xxx" --archive  # 强制归档
```

### 3. 常态化 Lint（体检）
```bash
python3 cli.py lint
python3 cli.py lint --auto-fix  # 自动修复
python3 cli.py lint --check-type orphan  # 只检查孤立页面
```

### 4. 状态和统计
```bash
python3 cli.py status  # 查看状态
python3 cli.py stats   # 查看统计
```

## 文件结构

```
dinox-wiki-evolution/
├── ingest.py          # 两步 CoT Ingest
├── query.py           # 多相位 Query
├── lint.py            # Lint 体检
├── cli.py             # CLI 入口
├── maintain.py        # index/log 维护
├── test_ingest.py    # Ingest 测试
├── test_query.py      # Query 测试
├── test_lint.py      # Lint 测试
├── wiki/
│   ├── entities/     # 实体页
│   ├── decisions/    # 决策页
│   ├── queries/     # 查询归档
│   └── summaries/   # 摘要页
├── system/
│   ├── index.md     # 全局索引
│   ├── log.md       # 时间线日志
│   └── purpose.md   # 使命宣言
└── config/
    └── prompts/     # Prompt 模板
```

## 设计参考

- **Karpathy LLM Wiki**: 三层架构（raw/wiki/schema）+ 三大操作（Ingest/Query/Lint）
- **nashsu/llm_wiki**: 两步 CoT + 知识图谱 + 4信号相关性模型

## 核心设计

### 两步 CoT Ingest

```
Step 1: Analyze
- 输入: raw content + current wiki state
- 输出: key_entities, connections, contradictions, affected_pages

Step 2: Generate
- 输入: analysis + raw content
- 输出: new_pages, wikilinks, index_updates, log_entry
```

### 多相位 Query

```
Phase 1: Navigate - 读 index.md 确定方向
Phase 2: Retrieve - 关键词搜索 + wikilinks 图谱遍历
Phase 3: Synthesize - LLM 合成答案 + 来源标记
```

### Lint 体检

- 矛盾检测
- 孤立页面检测
- 孤儿链接检测
- 缺失实体检测
- 过时决策检测

## 运行测试

```bash
cd /root/.openclaw/skills/dinox-wiki-evolution

python3 test_ingest.py
python3 test_query.py
python3 test_lint.py
```

## 环境变量

```bash
export LLM_API_URL="http://localhost:11434/api/generate"
export LLM_MODEL="qwen2.5:7b"
export DINO_BOX_ID="019d3dd9-30ce-76c1-9597-af7ef984be61"
```

## 后续计划

- [ ] Dinox CLI 完整集成
- [ ] 向量检索增强
- [ ] 知识图谱可视化
- [ ] Louvain 社区检测
- [ ] Deep Research

---

**版本**: v1.0
**创建**: 2026-05-06
**参考**: Karpathy LLM Wiki + nashsu/llm_wiki
