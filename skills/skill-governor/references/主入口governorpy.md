---
title: "主入口（governor.py）"
description: "[待润色] 主入口（governor.py）的详细说明"
---

## 主入口（governor.py）

## 主入口（governor.py）

**完整流程调度**：Meta-Gate → Decompose → Optimize → Orchestrate → Monitor → Quality

**使用示例**：
```bash
# 完整流程
python3 scripts/governor.py --task "复杂任务描述" --mode full

# 只运行核心功能
python3 scripts/governor.py --task "简单任务" --mode core

# 预览模式
python3 scripts/governor.py --task "任务" --dry-run

# 直接调用模块
python3 scripts/governor.py --module core/meta_gate.py --module-args "--task '任务' --json"
```

---
