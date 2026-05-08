---
description: '技能目录同轮热刷新技能：当 available_skills 与磁盘不一致时，扫描并把新技能在当前轮纳入决策。


  触发场景：用户明确请求此功能时


  关键词：catalog、hot、swap'
metadata: {}
name: catalog-hot-swap
---



# Catalog-Hot-Swap Skill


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


## Description
技能目录同轮热刷新技能。当用户调用新技能或长任务链需要加载新工具时，将 available_skills 索引刷新从 next-turn 提前至 same-turn，消除切换等待感。

## Trigger Conditions
- 用户提到某个技能名但当前上下文未加载
- 长任务切换阶段需要调用新工具
- `available_skills` 列表与磁盘实际技能目录不一致
- 用户明确要求"刷新技能列表"

## Execution Steps

### Step 1: 扫描磁盘技能目录
```bash
ls ~/.openclaw/skills/ 2>/dev/null
ls /root/.openclaw/workspace-general-agent/skills/ 2>/dev/null
ls /usr/lib/node_modules/openclaw/skills/ 2>/dev/null
```

### Step 2: 与当前 available_skills 对比
- 检查新增技能（磁盘有但 available_skills 没有）
- 检查已删除技能（available_skills 有但磁盘没有）

### Step 3: 读取新技能的 SKILL.md
对于新发现的技能，立即读取其 SKILL.md 获取 description 和 trigger conditions。

```bash
cat ~/.openclaw/skills/<skill-name>/SKILL.md
```

### Step 4: 在当前轮次应用
将新技能纳入本轮决策，不等待下一轮对话。

## Rules
1. **同轮生效**：发现新技能后，本轮即可调用，不需要等用户再说一次
2. **懒加载**：只在需要时读取 SKILL.md，不全量预加载
3. **优先级**：workspace 本地技能 > `~/.openclaw/skills/` > 系统级技能
4. **失效条件**：技能目录不可读、SKILL.md 格式错误时，降级为提示用户

## Quick Reference
技能目录扫描命令（一键执行）：
```bash
echo '=== workspace ===' && ls /root/.openclaw/workspace-general-agent/skills/ 2>/dev/null
echo '=== user ===' && ls ~/.openclaw/skills/ 2>/dev/null
echo '=== system ===' && ls /usr/lib/node_modules/openclaw/skills/ 2>/dev/null
```

## Integration
- 与 `long-task-skill` 配合，在任务切换阶段自动触发
- 与 `orchestration-frontdoor` 配合，任务入队前刷新可用工具集
- heartbeat 时可顺带执行一次，保持目录索引新鲜

## Notes
- 本技能解决的核心问题：用户说"用 X 技能"，但当前上下文的 available_skills 是旧版本，需要重启才能看到新技能
- 解决方案：主动扫描磁盘，同轮纳入，无需重启


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.