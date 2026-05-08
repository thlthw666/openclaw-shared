#!/bin/bash
# 在每次会话开始前检查熔断器状态和上下文使用率
# 如果熔断器触发或上下文>70%，禁用memory_search

SCRIPT_DIR="$HOME/openclaw/scripts"

# 检查熔断器状态
python3 "$SCRIPT_DIR/memos_circuit_breaker.py" --check
BREAKER_STATUS=$?

if [ $BREAKER_STATUS -ne 0 ]; then
    echo "⚠️ MEMORY_GUARD: Circuit breaker triggered, disabling memory_search for this session"
    exit 1
fi

# 检查上下文使用率（需要从Gateway API获取，这里简化为示例）
# 实际实现中，可以调用Gateway的状态接口
CONTEXT_USAGE=$(curl -s http://localhost:8080/api/context/usage 2>/dev/null | jq -r '.percentage' || echo "0")

if [ "$CONTEXT_USAGE" -gt 70 ]; then
    echo "⚠️ MEMORY_GUARD: Context usage ${CONTEXT_USAGE}%, disabling memory_search for this session"
    exit 1
fi

echo "✅ MEMORY_GUARD: All checks passed (breaker: OK, context: ${CONTEXT_USAGE}%)"
exit 0