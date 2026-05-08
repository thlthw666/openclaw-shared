---
name: dinox-adapter
description: Use when an agent needs a stable Dinox decision layer: map user intent to Dinox read/write/admin commands, prefer safe read-path probes first, and enforce confirmation gates for write/admin operations.
metadata:
  clawdbot:
    emoji: 🔌
    requires:
      commands:
        - python3
        - dino
---

# Dinox Adapter

这是 **Dinox 的代理决策层**。

分工很简单：
- `dinox-cli`：底层执行层，只负责把命令跑通
- `dinox-adapter`：上层路由层，负责判断“该用哪个命令、先粗查还是细读、是否需要确认”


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


## 什么时候用

当你遇到下面这些请求时，用这个 skill：
- “帮我查 Dinox 里有没有某主题笔记”
- “先看一下图谱/统计，再决定怎么查”
- “我想新增/修改/删除 Dinox 里的对象，你先告诉我会动什么”
- “我不知道 Dinox 有哪些命令，先帮我映射一下”

## 使用顺序

1. 先看 `references/command-map.md`
2. 再按 `references/risk-policy.md` 判断风险层级
3. 按 `references/prompt-patterns.md` 组织提问和输出
4. 真正执行时，调用底层 `dino ...` 或 `python3 .../dino.py ...`

## 默认路由规则

### Read tier
优先走只读路径，先粗查再细读：
- 命令面：`python3 /root/.openclaw/skills/dinox-cli/scripts/list_commands.py`
- 笔记搜索：`dino note search "关键词" --limit 5 --offset 0 --format json --offline`
- 图谱统计：`dino graph stats --format json --offline`
- 元信息统计：`dino meta stats --format json --offline`
- 命令 schema：`dino schema --offline`

### Write tier
涉及新增/更新时：
- 先复述目标对象
- 明确要执行的动作
- 用户确认后再执行

### Admin tier
涉及配置、存储、daemon、update 时：
- 默认高风险
- 必须先说明影响面
- 必须拿到明确确认

## 关系说明

- 这里不直接扩展 Dinox 数据模型。
- 这里也不替代 `dinox-cli` 的底层执行能力。
- 它只是让代理别再“看见 Dinox 却不知道该先打哪一枪”。

## 当前读层已验证可用

已验证通过的读路径：
- `dino note search "QMT" --limit 3 --offset 0 --format json --offline`
- `dino graph stats --format json --offline`
- `dino meta stats --format json --offline`
- `dino schema --offline`

其中 note search 需要显式或由 wrapper 自动补上 `--offset 0`，这是当前稳定调用约束。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.