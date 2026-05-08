---
title: "Core Capabilities"
description: "配置管理、模型配置、权限管理、代理管理、健康监控、故障排查的完整操作指南"
---

## Core Capabilities

## Core Capabilities

### 1. Configuration Management

#### Read Configuration
```python
# Get full configuration
gateway config.get

# Get specific path
gateway config.get agents.defaults.model

# View schema
gateway config.schema
```

#### Modify Configuration

**⚠️ CRITICAL RULES:**
- `config.patch` **REPLACES** entire objects, not partial updates
- Always include complete arrays (e.g., all agents in `agents.list`)
- Backup before modifying: `cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup.$(date +%Y%m%d_%H%M%S)`

**Safe Modification Pattern:**
```python
# Step 1: Get current config
config = gateway config.get

# Step 2: Modify in Python
# Step 3: Apply with complete structure
gateway config.patch {"agents": {"list": [...all_agents...]}}
```

### 2. Model Configuration

#### Current Agent Setup (as of 2026-02-14)

| Agent ID | Purpose | Model | Notes |
|----------|---------|-------|-------|
| defaults | Default settings | kimi-code/kimi-for-coding | Fallback model |
| stock-analyst-agent | Investment analysis | kimi-code/kimi-for-coding | Elevated permissions |
| writer-agent | Writing tasks | gemini-3-pro-preview-thinking | Reasoning model |
| tech-explorer-agent | Technical research | claude-opus-4-6 | 1M context |
| cognitive-agent | Cognitive processing | kimi-code/kimi-for-coding | Deep thinking |
| trend-agent | Trend analysis | zai-org/GLM-4.6 | Real-time |

#### Change Agent Model

```bash
# 推荐：使用 model-governor（新增/切换/验证一体）
model-governor list
model-governor switch --agent stock-analyst-agent --model sixmq/gpt-5.4-mini
model-governor check sixmq/gpt-5.4-mini

# 或手动 patch（不推荐，缺少备份和验证）
```python
# 1. Backup
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup

# 2. Read current config
config = gateway config.get
agents_config = config.agents

# 3. Modify specific agent
for agent in agents_config.list:
    if agent.id == "target-agent":
        agent.model = {"primary": "new-model-name"}

# 4. Apply complete patch
gateway config.patch {"agents": agents_config}

# 5. Verify
session_status
```

## 模型治理三层收口 SOP（2026-04-21 新增）

当任务是“切代理模型 / 代理还在跑旧模型 / 六代理模型治理”时，优先按以下顺序执行：

1. **查三层**
   - 配置层：`openclaw.json` 中对应 agent 的 `model.primary`
   - 状态层：`openclaw models status --agent <agent-id>`
   - 会话层：`session_status(agent:<sessionKey>)`
2. **判断病灶**
   - 配置层错 → 只改单代理配置
   - 配置层对但会话漂 → 优先收回 session 默认
   - 配置已改但运行态没吃到 → 交给 gateway-management 判断 reload 路径
   - 只有确认 agent 级 `models.json` 缺 provider/id 时，才考虑目录补齐
3. **canary 纪律**
   - 一次只改一台
   - fallback 不乱动
   - 三层一致后才算成功

详细 SOP：
- `/root/.openclaw/workspace-tech-explorer-agent/docs/plans/2026-04-21-model-governance-three-layer-sop.md`

### 3. Permission Management

#### Channel Permissions

**WhatsApp/Feishu Channel Security:**
```json
{
  "channels": {
    "whatsapp": {
      "allowFrom": ["+15555550123"],
      "groups": {
        "*": { "requireMention": true }
      }
    },
    "feishu": {
      "allowFrom": ["user_id_1", "user_id_2"],
      "groups": {
        "chat_id": { "requireMention": false }
      }
    }
  }
}
```

#### Agent Permissions

**Security Levels:**
- `standard`: Default, restricted tool access
- `elevated`: Extended permissions (file operations, external calls)

**Best Practice:** Only stock-analyst-agent and similar high-trust agents should have `elevated` permissions.

### 4. Agent Group Management

#### List All Agents
```python
sessions_list(limit=50)
```

#### Check Agent Status
```python
session_status(sessionKey="agent:stock-analyst-agent:main")
```

#### Send Message to Agent
```python
sessions_send(
  sessionKey="agent:stock-analyst-agent:main",
  message="Check stock prices for AAPL"
)
```

#### Spawn Sub-Agent
```python
sessions_spawn(
  agentId="stock-analyst-agent",
  task="Analyze market trends",
  label="market-analysis"
)
```

### 5. Health Monitoring

#### Automated Health Check

Run the bundled health check script:
```bash
python3 skills/openclaw-admin/scripts/health_check.py
```

#### Manual Health Checks

```python
# Check gateway status
openclaw status

# Validate configuration
openclaw doctor --non-interactive

# View logs
openclaw logs --tail 100

# Check specific service
openclaw health
```

#### Monitoring Checklist

**Daily:**
- [ ] Gateway running (`openclaw status`)
- [ ] No config validation errors
- [ ] Disk space < 80%
- [ ] Memory usage normal

**Weekly:**
- [ ] Review agent activity logs
- [ ] Check for failed cron jobs
- [ ] Validate backup integrity
- [ ] Review permission changes

**Monthly:**
- [ ] Full configuration backup
- [ ] Security audit (permissions)
- [ ] Update model versions
- [ ] Clean old session files

### 6. Troubleshooting

#### Config Validation Failed

```bash
# Check exact errors
openclaw doctor

# Auto-fix common issues
openclaw doctor --fix

# Manual recovery
cp ~/.openclaw/openclaw.json.backup ~/.openclaw/openclaw.json
gateway restart
```

#### Agent Not Responding

```python
# Check agent status
sessions_list(activeMinutes=60)

# Restart agent session
# (Spawn new session with same agent)
sessions_spawn(agentId="problematic-agent", task="restart")

# Check agent logs
openclaw logs --agent problematic-agent
```

#### Model API Errors

```python
# Check model configuration
gateway config.get agents.defaults.model

# Verify API keys
gateway config.get models.providers

# Test with status check
session_status
```

### 7. Backup and Recovery

#### Automated Backup

```bash
# Run bundled backup script
python3 skills/openclaw-admin/scripts/backup_config.py
```

#### Manual Backup

```bash
# Full backup
tar -czf openclaw-full-backup-$(date +%Y%m%d).tar.gz ~/.openclaw

# Config only
cp ~/.openclaw/openclaw.json ~/openclaw-config-backup-$(date +%Y%m%d).json

# Agents config
tar -czf agents-config-backup-$(date +%Y%m%d).tar.gz ~/.openclaw/agents
```

#### Recovery

```bash
# Restore from backup
cp ~/openclaw-config-backup-YYYYMMDD.json ~/.openclaw/openclaw.json
gateway restart

# Full restore
tar -xzf openclaw-full-backup-YYYYMMDD.tar.gz -C /
```
