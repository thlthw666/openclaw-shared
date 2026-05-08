---
description: '按指定策略视角问股，支持均线金叉、缠论、波浪理论、多头趋势等策略化分析。


  触发场景：用户询问股票分析、市场数据、技术指标时


  关键词：strategy、ask、stock'
metadata: {}
name: strategy-ask-stock
---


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




# strategy-ask-stock

适用于：
- 用缠论分析某只股票
- 用波浪理论/趋势跟随看是否适合加仓
- 做多轮策略问答


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.