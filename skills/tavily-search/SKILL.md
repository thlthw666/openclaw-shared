---
description: 'Tavily AI 搜索引擎集成，提供结构化网络搜索结果。支持实时信息检索、新闻查询、研究资料搜集。需要设置 TAVILY_API_KEY
  环境变量。


  触发场景：用户明确请求此功能时


  关键词：tavily、search'
metadata:
  requires:
    commands:
    - python3
name: tavily-search
---



# Tavily Search Skill

Tavily AI 搜索引擎集成，专为 AI Agent 设计的搜索 API。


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


## 功能特点
- 结构化搜索结果（标题、摘要、URL、内容）
- 支持搜索深度控制（basic/advanced）
- 支持指定搜索域名
- 返回 AI 优化的摘要

## 配置
### 环境变量
```bash
export TAVILY_API_KEY="your_key_here"
export TAVILY_BASE_URL="https://api.tavily.com"
```

## 使用方法
### 命令行
```bash
python3 search.py "量子计算最新进展"
python3 search.py "量子计算最新进展" --depth advanced
```

### Python API
```python
from tavily_search import tavily_search

results = tavily_search(
    query="量子计算最新进展",
    search_depth="basic",
    max_results=5,
)
```

## 与系统整合
搜索技能优先级：Tavily > web_fetch > browser

## 使用场景
- 实时新闻查询
- 研究资料搜集
- 价格对比（需要实时数据时）
- 技术文档查找


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.