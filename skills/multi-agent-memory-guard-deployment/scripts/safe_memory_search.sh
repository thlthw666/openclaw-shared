#!/bin/bash
# 在每次调用memory_search前自动检查
# 超过阈值时自动跳过，避免进一步加重上下文负担

QUERY="$1"
SCRIPT_DIR="$HOME/openclaw/scripts"

# 快速检查上下文使用率
CONTEXT_USAGE=$(curl -s http://localhost:8080/api/context/usage 2>/dev/null | jq -r '.percentage' || echo "0")

if [ "$CONTEXT_USAGE" -gt 70 ]; then
    echo "⚠️ MEMORY_GUARD: Context usage ${CONTEXT_USAGE}%, skipping memory search to prevent overload"
    echo "[]"  # 返回空结果
    exit 0
fi

# 上下文安全，执行正常的memory_search
memory_search "$QUERY"