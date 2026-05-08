---
name: openclaw-troubleshooting
description: Troubleshoot and fix OpenClaw Gateway startup failures, OOM issues, and configuration errors
---

# OpenClaw Troubleshooting

## When to use
- OpenClaw service stuck in activating/auto-restart loop
- OOM (Out of Memory) killer terminating OpenClaw processes
- Configuration validation errors in systemd logs
- Gateway fails to respond to `openclaw status` commands

## Prerequisites
- OpenClaw installed (typically in ~/.openclaw/)
- systemd service configured
- Root or sudo access

## Diagnostic Steps

### 1. Check service status
```bash
systemctl status openclaw.service
journalctl -u openclaw.service -n 100 --no-pager
```

Look for:
- "Unrecognized key" errors → configuration schema mismatch
- "OOM killer" messages → memory exhaustion
- Port binding errors → check with `ss -tlnp | grep -E '8765|8766|8767|18789'`

### 2. Validate configuration
```bash
openclaw doctor --fix  # May timeout if service is broken
jq . ~/.openclaw/openclaw.json  # Manual validation
```

### 3. Check memory usage
```bash
free -h
ps aux | grep openclaw | awk '{sum+=$6} END {print sum/1024 " MB"}'
```

## Common Issues & Fixes

### Issue 1: Configuration key errors
**Symptom**: `agents: Unrecognized key: "tech-explorer-agent"` or `<root>: Unrecognized key: "mcpServers"`

**Cause**: Invalid agent references in channels configuration (e.g., `channels.feishu.accounts.tech-explorer-agent` when agent doesn't exist)

**Fix**:
```bash
# Backup first
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup

# Remove invalid agent references from channels
jq 'del(.channels.feishu.accounts."tech-explorer-agent")' ~/.openclaw/openclaw.json > /tmp/fixed.json
mv /tmp/fixed.json ~/.openclaw/openclaw.json

systemctl restart openclaw.service
```

### Issue 2: OOM (Out of Memory) killer
**Symptom**: `A process of this unit has been killed by the OOM killer` in journalctl

**Cause**: Too many agents running simultaneously on low-memory systems (< 4GB RAM)

**Fix**: Reduce active agents
```bash
# Backup
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup

# Disable all agents except general-agent
jq '.agents.list = [.agents.list[] | select(.name == "general-agent")]' ~/.openclaw/openclaw.json > /tmp/fixed.json
mv /tmp/fixed.json ~/.openclaw/openclaw.json

systemctl restart openclaw.service
```

**Memory guidelines**:
- 1 agent: ~2GB RAM
- 3 agents: ~4GB RAM
- 5+ agents: 8GB+ RAM recommended

### Issue 3: Gateway unresponsive
**Symptom**: `openclaw status` times out, but process is running

**Cause**: Gateway still loading skills/agents (can take 20-40s)

**Fix**: Wait and verify via HTTP
```bash
# Wait for gateway ready log
journalctl -u openclaw.service -f | grep "gateway ready"

# Test HTTP endpoint
curl -s http://localhost:18789/health || echo "Still starting..."

# Check WebSocket
journalctl -u openclaw.service | grep "ws client ready"
```

### Issue 4: Duplicate skills consuming resources
**Symptom**: Slow startup, high memory usage

**Fix**: Configure OpenClaw to use Hermes global skills
```bash
# Backup
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup

# Add Hermes skills path
jq '.skills.paths = ["~/.hermes/skills", "~/.openclaw/skills"]' ~/.openclaw/openclaw.json > /tmp/fixed.json
mv /tmp/fixed.json ~/.openclaw/openclaw.json

# Remove duplicate skills (keep only openclaw-admin, openclaw-mem)
cd ~/.openclaw/skills
find . -maxdepth 1 -type d ! -name '.' ! -name 'openclaw-*' -exec rm -rf {} +
find . -maxdepth 1 -type l -delete

systemctl restart openclaw.service
```

## Verification

After fixes, verify:
```bash
# Service running
systemctl is-active openclaw.service

# Gateway responding
curl -s http://localhost:18789/health

# Memory usage acceptable
free -h | grep Mem

# No restart loops
journalctl -u openclaw.service --since "5 minutes ago" | grep -c "Started"  # Should be 1
```

## Pitfalls
- Don't run `openclaw doctor --fix` if service is broken (will timeout)
- Always backup config before editing
- `openclaw status` timing out doesn't mean service is broken — check HTTP endpoint
- Symbolic links in skills directory need special handling (`find -type l -delete`)
- Channel configurations can reference non-existent agents — validate agent names exist in `agents.list`

## Related
- OpenClaw config schema: ~/.openclaw/openclaw.json
- Service logs: `journalctl -u openclaw.service`
- Health check script: ~/.openclaw/health_check.py (doesn't consume tokens)
