---
title: skill-governor
description: 超级管理技能，任务全生命周期管理，包含任务分解、成本优化、运行时监控
tags: [skill, governor, task, lifecycle]
agent: [all]
---

# skill-governor

## 定位

超级管理技能，任务全生命周期管理。

## 核心脚本（45个）

### 核心功能
- `decompose_task.py` - 任务分解
- `orchestrate_execution.py` - 执行编排
- `compress_context.py` - Token压缩
- `optimize_cost.py` - 成本优化

### 运行时治理
- `shadow_metrics.py` - 运行时监控
- `event_bridge.py` - 事件桥接
- `classify_*_faults.py` - 故障诊断

### 进化学习
- `promote_patterns.py` - 模式晋升
- `evolution_writeback.py` - 经验写回
- `auto_evolve.py` - 自动进化

## 常用命令

```bash
# 任务分解（最常用）
python3 ~/.openclaw/skills/skill-governor/scripts.v2/governor.py \
  --task "<任务>" --mode core

# 运行时监控
python3 ~/.openclaw/skills/skill-governor/scripts.v2/runtime/monitoring/shadow_metrics.py

# 成本优化
python3 ~/.openclaw/skills/skill-governor/scripts.v2/core/optimize_cost.py
```

## 使用场景

| 场景 | 命令 |
|------|------|
| 复杂任务（>5步） | 先分解 |
| Token 消耗高 | compress_context |
| 任务成功率低 | shadow_metrics |
| 重复错误 | promote_patterns |

## 相关链接

- 规则：[[evolution-rules|演化规则]]
- 记忆：[[memory-system|记忆系统]]
- 错误：[[error-patterns|错误模式]]

---

*skill-governor 是 OpenClaw 4.27 的核心能力之一*
