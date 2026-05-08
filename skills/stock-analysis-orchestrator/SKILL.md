---
description: '总控技能。综合市场环境、单股分析和报告生成，产出完整的投资决策面板。


  触发场景：用户询问股票分析、市场数据、技术指标时


  关键词：stock、analysis、orchestrator'
metadata: {}
name: stock-analysis-orchestrator
---



# stock-analysis-orchestrator

当用户希望批量分析股票、生成决策面板、做收盘复盘时使用。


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


## Flow
1. 如无环境判断，先调 `market-regime-review`
2. 对每只股票调 `stock-single-analyzer`
3. 汇总后调 `report-and-push`


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.