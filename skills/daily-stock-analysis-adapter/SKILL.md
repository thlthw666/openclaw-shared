---
description: '内部适配层。统一桥接 daily_stock_analysis 的 CLI、HTTP API 或 Python 模块，向上提供标准化 JSON
  输出。


  触发场景：用户询问股票分析、市场数据、技术指标时


  关键词：daily、stock、analysis、adapter'
metadata: {}
name: daily-stock-analysis-adapter
---



# daily-stock-analysis-adapter

仅供其他技能调用，不面向用户直接暴露。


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


## Supported Operations
- market_review
- single_stock_analysis
- watchlist_parse
- strategy_query
- signal_backtest
- report_materialize

## Rules
- 优先返回结构化 JSON
- 外部源失败时尽量降级
- 不直接输出最终用户文案
- 个股/ETF基础分析默认走 daily_stock_analysis
- 如果标的是 A 股 ETF/基金代码（如 159xxx / 51xxxx / 56xxxx 等），自动补充：
  - Tavily 新闻搜索摘要与命中
  - qieman MCP 的基金/ETF详情、业绩、重仓持仓
- qieman 主要用于 ETF/基金层增强，不替代个股主分析链路
- 股票（日线主链路）自动补充：
  - AkShare 日线历史数据（主源）
  - Tushare 日指标（若环境可用则自动增强）
  - `stock-analysis` 技能内公告抓手
  - `stock-analysis` 技能内资金流抓手
- 在具备 `BASE_URL / API_KEY / MODEL_ID` 的环境下，自动调用模型深推，补充 `deep_reasoning`


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.