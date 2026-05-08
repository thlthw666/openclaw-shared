#!/bin/bash
# Disable OpenClaw agent heartbeat task by commenting out HEARTBEAT.md rules
# Usage: ./disable_heartbeat_task.sh <agent-name>

set -e

if [ -z "$1" ]; then
  echo "Usage: $0 <agent-name>"
  echo "Example: $0 trend-agent"
  exit 1
fi

AGENT_NAME="$1"
WORKSPACE_DIR="/root/.openclaw/workspace-${AGENT_NAME}"
HEARTBEAT_FILE="${WORKSPACE_DIR}/HEARTBEAT.md"

if [ ! -f "$HEARTBEAT_FILE" ]; then
  echo "Error: HEARTBEAT.md not found at $HEARTBEAT_FILE"
  exit 1
fi

echo "Backing up original HEARTBEAT.md..."
cp "$HEARTBEAT_FILE" "${HEARTBEAT_FILE}.backup.$(date +%Y%m%d_%H%M%S)"

echo "Commenting out execution rules in HEARTBEAT.md..."
cat > "$HEARTBEAT_FILE" << 'EOF'
# HEARTBEAT.md

{agent-name} scheduled tasks are paused.

<!-- 
Original rules commented out - restore by uncommenting this block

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
EOF

# Replace placeholder with actual agent name
sed -i "s/{agent-name}/${AGENT_NAME}/g" "$HEARTBEAT_FILE"

echo "Done. HEARTBEAT.md has been updated."
echo "Agent will now only respond with HEARTBEAT_OK without executing tasks."
echo ""
echo "To verify:"
echo "  cat $HEARTBEAT_FILE"
echo ""
echo "To restore:"
echo "  Uncomment the rules block in HEARTBEAT.md or restore from backup"
