---
name: "disable-openclaw-agent-heartbeat-task"
description: "How to disable or pause an OpenClaw agent's scheduled heartbeat task by commenting out execution rules in HEARTBEAT.md. Use when the user wants to stop daily scans, pause automated checks, disable periodic tasks, suspend scheduled operations, or turn off recurring agent jobs — even if they phrase it as 'stop the daily task', 'pause the trend scan', 'disable the cron job', or 'turn off automatic checks'. This skill covers identifying the real trigger mechanism (HEARTBEAT.md rules vs cron config), safely commenting out rules while preserving them for future restoration, and understanding the difference between system health checks (HEARTBEAT_OK messages) and actual task execution."
metadata: { "openclaw": { "emoji": "⏸️" } }
---

# Disable OpenClaw Agent Heartbeat Task

Safely pause an OpenClaw agent's scheduled task by commenting out its HEARTBEAT.md execution rules while preserving the configuration for future restoration.

## When to use this skill

- When you need to temporarily stop an agent's daily or periodic automated tasks
- When the user asks to "pause", "disable", or "stop" scheduled operations but may resume them later
- When you need to distinguish between system health checks and actual task execution
- When you want to preserve task configuration while preventing execution

## Steps

### 1. Verify the current task status

Check the agent's cron configuration first to understand what's actually running:

```bash
# Check cron tasks in the agent's workspace
cat /root/.openclaw/workspace-{agent-name}/.openclaw/cron.yml
```

**Why this matters:** The cron config shows scheduled tasks, but a task being `enabled: false` means it's already disabled at the cron level. However, this doesn't mean the task isn't running — OpenClaw agents can execute tasks through other trigger mechanisms.

### 2. Identify the real trigger mechanism

OpenClaw agents have two execution paths:
- **Cron-based**: Scheduled tasks defined in `cron.yml`
- **Rule-based**: Execution rules defined in `HEARTBEAT.md` that trigger when the agent receives heartbeat polls or user commands

**Why this matters:** Even if cron is disabled, the agent may still execute tasks based on rules in `HEARTBEAT.md`. The `HEARTBEAT_OK` messages you see are system health checks from OpenClaw Gateway — they don't indicate task execution, but they can trigger rule-based execution if rules are defined.

Locate the HEARTBEAT.md file:

```bash
# Typical location
/root/.openclaw/workspace-{agent-name}/HEARTBEAT.md
```

### 3. Comment out execution rules in HEARTBEAT.md

Edit the HEARTBEAT.md file and comment out all execution logic while preserving the original rules:

```markdown
# HEARTBEAT.md

{agent-name} scheduled tasks are paused.

<!-- 
Original rules commented out:

## Daily 08:00 Full Scan

Trigger conditions:
- Every day at 08:00 Beijing time (UTC 00:00)
- Check heartbeat-state.json date field
- If date != today, execute full scan

Execution steps:
1. Deep research + crawler search for global top 10 trends (exclude sports/entertainment)
2. Identify top 3-5 China-relevant trends
3. Analyze X/Twitter hot topics
4. For each top 10 topic analyze: status/today's change/drivers/transmission path/market impact/failure conditions
5. Create Feishu doc (title format: "## 08:00 Full Scan (Beijing Time YYYY-MM-DD)")
6. Sync 10 records to Feishu Bitable
7. Update heartbeat-state.json
8. Send Feishu DM notification
-->
```

**Why this matters:** Commenting instead of deleting preserves the complete task definition for easy restoration. The agent will now respond to heartbeat polls with `HEARTBEAT_OK` but won't execute any actual tasks.

### 4. Verify the change

After editing, confirm the file was updated:

```bash
cat /root/.openclaw/workspace-{agent-name}/HEARTBEAT.md
```

The agent should now only respond with `HEARTBEAT_OK` to heartbeat polls without executing any operations.

## Pitfalls and solutions

❌ **Wrong approach:** Assuming `HEARTBEAT_OK` messages mean tasks are running
→ **Why it fails:** `HEARTBEAT_OK` is just a health check response from OpenClaw Gateway. It doesn't indicate task execution.
→ ✅ **Correct approach:** Check `HEARTBEAT.md` for actual execution rules and verify what triggers real task execution.

❌ **Wrong approach:** Only disabling the cron task and assuming that stops everything
→ **Why it fails:** OpenClaw agents can execute tasks through `HEARTBEAT.md` rules even when cron is disabled. The rules trigger on heartbeat polls or user commands.
→ ✅ **Correct approach:** Comment out execution rules in `HEARTBEAT.md` to prevent rule-based execution.

❌ **Wrong approach:** Deleting the rules from `HEARTBEAT.md`
→ **Why it fails:** You lose the complete task definition and will need to reconstruct it from scratch when resuming.
→ ✅ **Correct approach:** Comment out the rules using HTML comments (`<!-- -->`) so they're preserved but inactive.

## Key code and configuration

### HEARTBEAT.md structure (commented out)

```markdown
# HEARTBEAT.md

{agent-name} scheduled tasks are paused.

<!-- 
Original rules commented out:

## {Task Name}

Trigger conditions:
- {When this task should run}
- {State checks or time conditions}

Execution steps:
1. {Step 1}
2. {Step 2}
...
-->
```

### Restoration process

To resume the task, simply uncomment the rules in `HEARTBEAT.md`:

```bash
# Edit the file
vim /root/.openclaw/workspace-{agent-name}/HEARTBEAT.md

# Remove the <!-- and --> comment markers
# Save and exit
```

The agent will immediately start responding to the rules again on the next heartbeat poll.

## Environment and prerequisites

- Access to the OpenClaw agent's workspace directory (typically `/root/.openclaw/workspace-{agent-name}/`)
- Write permissions to edit `HEARTBEAT.md`
- Understanding of the agent's task structure and trigger mechanisms

## Key concepts

**Cron vs HEARTBEAT.md:**
- `cron.yml`: Defines scheduled tasks that run at specific intervals
- `HEARTBEAT.md`: Defines execution rules that trigger when the agent receives heartbeat polls or commands
- An agent can execute tasks through either mechanism independently

**HEARTBEAT_OK messages:**
- These are system health checks from OpenClaw Gateway
- They indicate the agent is responsive, not that tasks are executing
- The agent checks `HEARTBEAT.md` rules when it receives these polls

**State preservation:**
- Commenting preserves the complete task definition
- Makes restoration trivial (just uncomment)
- Maintains documentation of what the task does and how it's configured

## Companion files

- `scripts/disable_heartbeat_task.sh` — automation script