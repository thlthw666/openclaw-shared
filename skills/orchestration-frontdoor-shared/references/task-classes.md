---
description: 长任务前门支持的任务类别与分流原则，帮助先判断该走哪条编排路径。
---

# Task Classes

## reminder
Use when the core job is to notify the user when a condition or time threshold is met.

Examples:
- 登录到期提醒
- 条件触发提醒
- 时间点提醒

## report
Use when the core job is to produce structured output on a schedule or after a data pull.

Examples:
- 午间热点推送
- 日报 / 周报
- 周期摘要

## inspection
Use when the core job is to check health/state and stay quiet unless there is an issue.

Examples:
- 服务健康检查
- 账号状态检查
- 链路探针

## long_form_delivery
Use when the core job is to generate a document-like deliverable, often with multiple stages and a final link.

Examples:
- 多视频综合整理
- 研究报告
- 长文档交付

Recommended add-on metadata when the final document should follow a reusable contract:
- `Delivery-Template: bdpan_course_bundle_v1`
- or another domain-specific template name that the worker can consume directly

## Tie-break Rule
If a task spans multiple classes, classify by the **final deliverable**, not the first step.
