---
description: '对分析信号和策略做历史验证，输出胜率、止盈止损命中率与有效/失效场景。


  触发场景：用户明确请求此功能时


  关键词：signal、backtester'
metadata: {}
name: signal-backtester
---



# signal-backtester

适用于：
- 这套策略靠谱吗
- 历史胜率是多少
- 回测一下过去一年表现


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
- tickers
- strategy
- start_date
- end_date
- metrics

## Outputs
- sample_size
- direction_win_rate
- tp_hit_rate
- sl_hit_rate
- best_conditions
- worst_conditions


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.