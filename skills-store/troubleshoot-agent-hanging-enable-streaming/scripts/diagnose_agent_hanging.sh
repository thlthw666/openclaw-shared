#!/bin/bash
# 诊断 OpenClaw 代理卡住问题的自动化脚本
# 用法: ./diagnose_agent_hanging.sh <agent-name> <session-id>

set -e

if [ $# -lt 2 ]; then
    echo "用法: $0 <agent-name> <session-id>"
    echo "示例: $0 stock-analyst-agent abc123"
    exit 1
fi

AGENT_NAME="$1"
SESSION_ID="$2"
SESSION_FILE="$HOME/.openclaw/sessions/$AGENT_NAME/$SESSION_ID.json"

if [ ! -f "$SESSION_FILE" ]; then
    echo "❌ 会话文件不存在: $SESSION_FILE"
    exit 1
fi

echo "=== 诊断代理: $AGENT_NAME ==="
echo ""

# 1. 检查会话状态
echo "📊 会话状态:"
cat "$SESSION_FILE" | jq '{
    status: .status,
    updatedAt: .updatedAt,
    totalTokens: .totalTokens,
    contextWindow: .contextWindow,
    contextUsage: (.totalTokens / .contextWindow * 100 | tostring + "%")
}'
echo ""

# 2. 检查最后的工具调用
echo "🔧 最后5条消息:"
cat "$SESSION_FILE" | jq '.messages[-5:] | .[] | {
    role: .role,
    type: .content[0].type,
    tool: (.content[0].name // "N/A"),
    is_error: (.content[0].is_error // false)
}'
echo ""

# 3. 检查自动压缩配置
echo "📦 压缩配置:"
cat "$HOME/.openclaw/config.json" | jq --arg agent "$AGENT_NAME" '{
    global: .compaction,
    agent: .agents[$agent].compaction // "继承全局配置"
}'
echo ""

# 4. 检查流式输出配置
echo "📡 流式输出配置:"
cat "$HOME/.openclaw/config.json" | jq --arg agent "$AGENT_NAME" '{
    global: .streaming,
    agent: .agents[$agent].streaming // "继承全局配置"
}'
echo ""

# 5. 检查 Gateway 日志
echo "📋 最近 Gateway 日志 (最后20条):"
journalctl -u openclaw-gateway -n 20 --no-pager 2>/dev/null || echo "⚠️  无法读取 systemd 日志,检查 Gateway 进程:"
ps aux | grep -i gateway | grep -v grep
echo ""

echo "=== 诊断完成 ==="
echo ""
echo "💡 建议:"
echo "  - 如果 status=running 且 updatedAt 超过10分钟,代理可能卡住"
echo "  - 如果最后一条工具调用有 tool_result 但无后续 assistant 消息,可能是模型调用超时"
echo "  - 如果 contextUsage > 80%,考虑调整压缩阈值"
echo "  - 如果 streaming=false,启用流式输出以实时监控进度"
