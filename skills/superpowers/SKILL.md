---
description: 'AI编程工作流框架 - 让AI像高级工程师一样工作。包含头脑风暴、TDD、代码审查、调试等完整工程方法论。


  触发场景：用户明确请求此功能时


  关键词：superpowers'
metadata:
  requires:
    commands:
    - bash
name: superpowers
---



# Superpowers for OpenClaw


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


## 概述

Superpowers 是一套完整的 AI 编程工作流框架，让你的 AI 助手像有经验的高级工程师一样工作 —— **先思考、再设计、后编码**。

**核心理念：让 AI 慢下来，把事情做对。**

## 新增工程基线：用户可见进度反馈

对于预计超过 15 秒、涉及多步工具调用、外部写入、或方案切换的工程任务，
**进度反馈也是工程交付的一部分**，不能等价视为“可选沟通”。

### 何时必须反馈进度
命中以下任一条件时，必须给用户一条简短、非重复的进度更新：
1. 开始执行后 15 秒仍未完成
2. 第一次外部写操作失败
3. 技术路径或执行方案发生切换
4. 已接近完成，但最终交付还差最后一步

### 进度反馈格式
固定 4 项：
- 已完成
- 当前卡点
- 已切换方案
- 下一次更新点

### 工程反模式
- 不要把 commentary / 内部推理当作用户已收到的进度
- 不要连续发送低增量的“我继续看 / 我再查”式过程播报
- 不要闷头做完才一次性抛最终结果

### 推荐节奏
- 起手占位一条
- 关键状态跳变时追加
- 最终结果一条收尾

## 安装的技能 (14个)

### 🧠 协作与规划
| 技能 | 触发场景 |
|------|----------|
| `brainstorming` | 创建功能、构建组件前，先讨论需求和设计 |
| `writing-plans` | 有需求规格后，编写详细实施计划 |
| `executing-plans` | 按计划分批执行，带检查点 |
| `using-superpowers` | 技能系统介绍和使用指南 |

### 🧪 测试驱动开发
| 技能 | 触发场景 |
|------|----------|
| `test-driven-development` | 实现任何功能或修复 bug 前，强制 RED-GREEN-REFACTOR |
| `verification-before-completion` | 声称完成前，验证实际通过 |

### 🐛 调试与审查
| 技能 | 触发场景 |
|------|----------|
| `systematic-debugging` | 遇到 bug 或测试失败时，4阶段根因分析 |
| `requesting-code-review` | 完成任务后请求代码审查 |
| `receiving-code-review` | 接收代码审查反馈时的处理流程 |

### 🌿 分支与工作流
| 技能 | 触发场景 |
|------|----------|
| `using-git-worktrees` | 需要隔离的开发环境时，创建 Git Worktree |
| `finishing-a-development-branch` | 完成开发后，决定合并/PR/保留/丢弃 |
| `subagent-driven-development` | 派遣子代理执行任务，带两阶段审查 |
| `dispatching-parallel-agents` | 并行派发独立任务 |

### 📝 元技能
| 技能 | 触发场景 |
|------|----------|
| `writing-skills` | 创建新的 Superpowers 技能 |

## 核心工作流

```
需求 → 头脑风暴 → 设计文档 → 实施计划 → TDD编码 → 代码审查 → 合并
```

## 使用方式

这些技能会在相应场景自动触发。你也可以在需要时手动引用：

```
请使用 brainstorming 技请规划这个功能
```

## 来源

移植自 [obra/superpowers](https://github.com/obra/superpowers) by Jesse Vincent

MIT License


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.