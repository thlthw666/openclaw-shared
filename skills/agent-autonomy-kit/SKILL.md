---
description: 'Stop waiting for prompts. Keep working.


  触发场景：用户明确请求此功能时


  关键词：agent、autonomy、kit'
homepage: https://github.com/itskai-dev/agent-autonomy-kit
metadata:
  openclaw:
    category: productivity
    emoji: 🚀
name: agent-autonomy-kit
version: 1.0.0
---


# Agent Autonomy Kit

Transform your agent from reactive to proactive.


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


## Quick Start

1. Create `tasks/QUEUE.md` with Ready/In Progress/Blocked/Done sections
2. Update `HEARTBEAT.md` to pull from queue and do work
3. Set up cron jobs for overnight work and daily reports
4. Watch work happen without prompting

## Key Concepts

- **Task Queue** — Always have work ready
- **Proactive Heartbeat** — Do work, don't just check
- **Continuous Operation** — Work until limits hit

See README.md for full documentation.


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.