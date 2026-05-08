---
title: "Enable Session Memory"
description: "会话级记忆开启指南：配置、生效条件与持久化逻辑。"
---

## Enable Session Memory

## Enable Session Memory

**CLI**
```bash
clawdbot config set agents.defaults.memorySearch.experimental.sessionMemory true
```

**JSON**
```json
{
  "agents": {
    "defaults": {
      "memorySearch": {
        "experimental": { "sessionMemory": true },
        "sources": ["memory", "sessions"]
      }
    }
  }
}
```

---
