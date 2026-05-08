---
title: "Advanced Operations"
description: "热重载配置、环境变量管理、Cron任务管理"
---

## Advanced Operations

## Advanced Operations

### Hot Reload Configuration

Most config changes apply automatically:
- Agent settings: Hot-applied
- Channel config: Hot-applied
- Model assignments: Hot-applied
- Gateway server settings: Requires restart

### Environment Variables

```json
{
  "env": {
    "OPENROUTER_API_KEY": "sk-or-...",
    "vars": { "GROQ_API_KEY": "gsk-..." }
  }
}
```

### Cron Job Management

```python
# List cron jobs
cron action=list

# Add new job
cron action=add job={...}

# Remove job
cron action=remove jobId=xxx
```
