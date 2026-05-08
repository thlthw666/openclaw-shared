---
description: '分析单只股票，输出技术面、基本面、风险点和关键价位。适用于“分析这只票”“给我买点止损位”“看看现在偏多还是偏空”等请求。


  触发场景：用户询问股票分析、市场数据、技术指标时


  关键词：stock、single、analyzer'
metadata: {}
name: stock-single-analyzer
---



# stock-single-analyzer

当用户要求分析单只股票时使用。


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


## Inputs
- ticker
- market
- strategy_context
- news_window_days
- include_fundamentals
- strict_risk_guard

## Outputs
- signal
- bias
- score
- entry_price
- stop_loss
- target_price
- core_thesis
- risks
- checklist
- search_summary
- news_hits
- daily_history（股票时自动补充，含日线摘要）
- announcements（股票时自动补充）
- announcement_summary（股票时自动补充）
- fund_flow（股票时自动补充）
- fund_profile（ETF/基金时自动补充）
- fund_performance（ETF/基金时自动补充）
- top_holdings（ETF/基金时自动补充）
- deep_reasoning（模型深推后的 summary/action/strengths/risks/catalysts）
- technical_indicators（RSI-14/MACD/布林带/ATR-14/趋势阶段/支撑位/压力位）
- volume_price（量价信号/5日量比）
- volatility（20日年化波动率/20日最大回撤）
- auto_levels（基于ATR+支撑位自动生成的止损/止盈价位）
- price_percentile（当前价格在历史区间的分位数）
- style_exposure（风格因子：大盘/小盘/成长/ETF + 行业归属）


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.