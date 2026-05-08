#!/bin/bash
# Diagnose pause-workflow agent status
# Usage: ./diagnose_agent_status.sh <agent_name> [session_id]

AGENT_NAME="${1:-stock-analyst-agent}"
SESSION_DIR="$HOME/.openclaw/sessions/$AGENT_NAME"

if [ ! -d "$SESSION_DIR" ]; then
  echo "Error: Agent directory not found: $SESSION_DIR"
  exit 1
fi

echo "=== Checking latest session ==="
ls -lt "$SESSION_DIR" | head -5

if [ -n "$2" ]; then
  SESSION_ID="$2"
else
  SESSION_ID=$(ls -t "$SESSION_DIR" | head -1)
fi

if [ -z "$SESSION_ID" ]; then
  echo "No sessions found"
  exit 1
fi

echo ""
echo "=== Latest session: $SESSION_ID ==="
SESSION_PATH="$SESSION_DIR/$SESSION_ID"

if [ ! -d "$SESSION_PATH" ]; then
  echo "Error: Session directory not found: $SESSION_PATH"
  exit 1
fi

echo ""
echo "=== Reading latest seq file ==="
LATEST_SEQ=$(ls -t "$SESSION_PATH" | grep '^[0-9]' | head -1)

if [ -z "$LATEST_SEQ" ]; then
  echo "No seq files found"
else
  echo "Latest seq: $LATEST_SEQ"
  echo "---"
  cat "$SESSION_PATH/$LATEST_SEQ" | tail -20
fi

echo ""
echo "=== Checking for running processes ==="
ps aux | grep "$AGENT_NAME" | grep -v grep || echo "No processes found"

echo ""
echo "=== Recent seq files (showing progression) ==="
ls -t "$SESSION_PATH" | grep '^[0-9]' | head -5

echo ""
echo "=== Diagnosis Summary ==="
SEQ_COUNT=$(ls "$SESSION_PATH" | grep '^[0-9]' | wc -l)
echo "Total seq files: $SEQ_COUNT"
echo "Latest seq: $LATEST_SEQ"
echo ""
echo "If seq numbers are increasing, agent is working normally."
echo "If sessions_send times out, agent may be in LLM inference (normal behavior)."
echo "Only intervene if seq hasn't changed for 30+ minutes AND no process is running."
