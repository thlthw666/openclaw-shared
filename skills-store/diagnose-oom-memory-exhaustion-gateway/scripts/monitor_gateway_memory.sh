#!/bin/bash
# Monitor OpenClaw Gateway memory usage and restart if threshold exceeded
# Usage: Run manually or add to crontab for periodic checks
# Example crontab: 0 * * * * ~/.openclaw/scripts/monitor_gateway_memory.sh >> ~/.openclaw/logs/memory-monitor.log 2>&1

THRESHOLD_MB=1500
GATEWAY_PID=$(pgrep -f openclaw-gateway)

if [ -z "$GATEWAY_PID" ]; then
    echo "Gateway not running"
    exit 1
fi

RSS_KB=$(ps -p $GATEWAY_PID -o rss= | tr -d ' ')
RSS_MB=$((RSS_KB / 1024))

echo "Gateway memory: ${RSS_MB}MB"

if [ $RSS_MB -gt $THRESHOLD_MB ]; then
    echo "⚠️  Memory exceeded ${THRESHOLD_MB}MB, restarting..."
    systemctl restart openclaw.service
fi
