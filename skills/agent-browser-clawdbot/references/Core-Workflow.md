---
title: "Core Workflow"
description: "agent-browser 核心工作流：打开页面 → 快照获取 refs → 基于 refs 交互（点击/填充）→ 重新快照确认变化"
---

## Core Workflow

## Core Workflow

```bash
# 1. Navigate and snapshot
agent-browser open https://example.com
agent-browser snapshot -i --json

# 2. Parse refs from JSON, then interact
agent-browser click @e2
agent-browser fill @e3 "text"

# 3. Re-snapshot after page changes
agent-browser snapshot -i --json
```
