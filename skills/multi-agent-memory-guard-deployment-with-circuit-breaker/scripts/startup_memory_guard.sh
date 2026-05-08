#!/bin/bash
# 在每次会话启动时检查熔断器状态和上下文使用率
# 如果任一条件触发，返回 exit 1，禁用本次会话的记忆搜索

BREAKER_STATUS=$(python3 ~/kimi-free-api/scripts/memos_circuit_breaker.py status 2>/dev/null || echo "unknown")
CONTEXT_USAGE=$(grep -oP 'budget:token_budget>\K\d+' ~/.kimi/prompts/system.md 2>/dev/null || echo "200000")
CONTEXT_USED=$(wc -c < /tmp/openclaw-context.txt 2>/dev/null || echo "0")
USAGE_PERCENT=$((CONTEXT_USED * 100 / CONTEXT_USAGE))

if [[ "$BREAKER_STATUS" == "open" ]] || [[ $USAGE_PERCENT -gt 70 ]]; then
    echo "MEMORY_GUARD_BLOCK: breaker=$BREAKER_STATUS, context=${USAGE_PERCENT}%"
    exit 1
fi
exit 0