---
name: dinox-wiki-evolution
description: Dinox LLM Wiki 完整实现，基于 Karpathy 理念 + nashsu/llm_wiki，提供两步 CoT Ingest、多相位 Query、常态化 Lint 体检
metadata:
  version: "1.0"
  created: "2026-05-06"
  requires:
    commands:
      - python3
      - dino
---

# dinox-wiki-evolution

Dinox LLM Wiki 完整实现，基于 Karpathy LLM Wiki 理念 + nashsu/llm_wiki 实现。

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

## 参考文档索引

| 文档 | 描述 |
|------|------|
| [README.md](README.md) | 完整使用指南 |
| [01-research-report.md](01-research-report.md) | 调研报告：全球顶尖 LLM Wiki 实现分析 |
| [02-design-document.md](02-design-document.md) | 设计文档：架构与实现细节 |
| [MASTER_WORKORDER.md](MASTER_WORKORDER.md) | 主工单：开发计划与进度 |

## 环境变量

```bash
export LLM_API_URL="http://localhost:11434/api/generate"
export LLM_MODEL="qwen2.5:7b"
export DINO_BOX_ID="019d3dd9-30ce-76c1-9597-af7ef984be61"
```

## 运行测试

```bash
cd /root/.openclaw/skills/dinox-wiki-evolution
python3 test_ingest.py
python3 test_query.py
python3 test_lint.py
```

## Out of Scope

本技能**不适用**于以下场景：
- 简单的文档查询（使用 `feishu-fetch-doc` 或 `web_fetch`）
- 实时搜索（使用 `web_search` 或 `tavily-search`）
- 静态知识库（使用 Dinox 原生功能）

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.
