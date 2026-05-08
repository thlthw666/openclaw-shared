---
description: 'OpenClaw 技能编排与协作中枢。当用户需要管理、协调、诊断跨技能工作时，触发本技能。


  触发场景：用户明确请求此功能时


  关键词：clawops'
metadata:
  requires:
    commands:
    - node
name: clawops
---



# ClawOps — OpenClaw 技能编排中枢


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


## 一句话定位（结论先行）
OpenClaw 的中央大脑，统一管理所有已安装技能的发现、依赖解析、调度编排、监控与故障恢复，将散落的技能整合为协调一致的智能系统。

## 核心能力
- **技能发现**：自动扫描已安装技能目录，构建可用技能索引
- **依赖解析**：分析技能间依赖关系，解决版本冲突
- **智能调度**：根据触发条件自动选择最优技能组合执行任务
- **集中监控**：统一日志、运行状态、健康检查
- **故障恢复**：检测失败/卡死技能，自动重启或切换备选方案
- **配置统一**：集中管理 secrets、API keys、跨技能配置
- **事件总线**：统一处理跨技能事件与消息传递

## 触发场景
- 用户说"调度技能"、"协调多个技能"、"技能管理"
- 需要发现已安装但未激活的技能
- 技能执行失败需要诊断和恢复
- 需要统一查看所有技能运行状态
- 复杂工作流需要跨技能编排

## 使用限制
- 需要完整的技能目录读取权限
- 依赖各技能的 _meta.json 或 SKILL.md 提供元信息
- 高级编排功能需要了解工作流结构

## 调用方式
本技能为核心框架技能，由 Agent 自动调用，无需用户直接触发。诊断命令：
```bash
# 查看已安装技能列表
ls ~/.openclaw/skills/
# 查看技能详细信息
cat ~/.openclaw/skills/<skill-name>/SKILL.md
# 查看 clawops 配置
cat ~/.openclaw/workspace-general-agent/skills/clawops/package.json
```

## 示例
用户："我有哪些技能可以用。" → ClawOps 扫描所有 SKILL.md，输出分类技能清单
用户："帮我用搜索+写作技能完成研究报告" → ClawOps 解析任务，调度 agent-reach + ljg-writes 协作


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.