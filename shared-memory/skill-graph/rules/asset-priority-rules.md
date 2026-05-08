---
title: 资产优先级规则
description: 执行任务时的资产选择优先级：Skill > API > 脚本 > 浏览器自动化
tags: [asset, priority, skill, execution]
agent: [all]
---

# 资产优先级规则

## 核心原则

执行任何任务前，必须按以下优先级选择工具：

| 优先级 | 资产类型 | 说明 |
|--------|---------|------|
| P0 | **Skill** | 已安装的专用技能 |
| P1 | **API** | 外部 API 调用 |
| P2 | **脚本** | 自定义脚本 |
| P3 | **浏览器自动化** | 最后手段 |

## 执行前检查清单

1. **有没有专用 Skill？**
   - 微信文章 → [[wechat-reader-rules|wechat-reader]]
   - 实时搜索 → tavily-search
   - 技术文档 → [[context7-mcp|context7]]

2. **有没有现成 API？**
   - Feishu API
   - Tavily API

3. **有没有可用脚本？**
   - `~/.openclaw/skills/*/scripts/`

4. **是否需要浏览器自动化？**
   - 只有当前三项都不可用时才使用

## 相关链接

- 详细规则：[[wechat-reader-rules|微信文章读取规则]]
- 演化规则：[[evolution-rules|核心规则体系]]
- 错误模式：[[error-patterns|常见错误]]

## 违反记录

违反此规则时必须记录到 Growth-Log.md：
- 时间
- 任务描述
- 违反原因
- 正确做法

---

*本规则是 [[evolution-rules|演化规则]] 的核心组成部分*
