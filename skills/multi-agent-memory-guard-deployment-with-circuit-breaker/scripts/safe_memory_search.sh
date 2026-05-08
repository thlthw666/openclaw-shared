#!/bin/bash
# 在每次调用 memory_search 前自动检查
# 如果防护触发，跳过记忆搜索并返回空结果

bash ~/kimi-free-api/scripts/startup_memory_guard.sh
if [[ $? -ne 0 ]]; then
    echo "Memory search skipped due to circuit breaker or high context usage"
    exit 0
fi
memory_search "$@"