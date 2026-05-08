#!/bin/bash
# Diagnose OpenClaw Gateway OOM (Out of Memory) issues
# This script checks memory usage, OOM killer logs, and circuit breaker status

echo "=== OpenClaw Gateway OOM Diagnostic ==="
echo ""

echo "[1/4] Checking Gateway process memory usage..."
ps aux | grep openclaw-gateway | grep -v grep
echo ""

echo "[2/4] Checking OOM Killer logs (last 20 entries)..."
dmesg | grep -i "killed process" | tail -20
echo ""

echo "[3/4] Checking recent large file operations..."
find ~/.openclaw -name "*.pdf" -o -name "*.html" -mtime -1 -exec ls -lh {} \; 2>/dev/null | head -10
echo ""

echo "[4/4] Checking circuit breaker status..."
if [ -f ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py ]; then
    python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py check
else
    echo "Circuit breaker script not found"
fi
echo ""

echo "=== Diagnostic Complete ==="
echo ""
echo "If Gateway memory > 1500MB or OOM killer logs show 'openclaw-gatewa', run:"
echo "  systemctl restart openclaw.service"
