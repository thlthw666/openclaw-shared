#!/bin/bash
# 为所有 OpenClaw 代理启用流式输出
# 用法: ./enable_streaming_all_agents.sh

set -e

CONFIG_FILE="$HOME/.openclaw/config.json"

if [ ! -f "$CONFIG_FILE" ]; then
    echo "❌ 配置文件不存在: $CONFIG_FILE"
    exit 1
fi

echo "📝 备份当前配置..."
cp "$CONFIG_FILE" "${CONFIG_FILE}.backup.$(date +%Y%m%d_%H%M%S)"

echo "🔧 启用全局流式输出..."
jq '.streaming = true' "$CONFIG_FILE" > "${CONFIG_FILE}.tmp" && mv "${CONFIG_FILE}.tmp" "$CONFIG_FILE"

echo "🔧 为所有代理显式启用流式输出..."
jq '.agents |= with_entries(.value.streaming = true)' "$CONFIG_FILE" > "${CONFIG_FILE}.tmp" && mv "${CONFIG_FILE}.tmp" "$CONFIG_FILE"

echo ""
echo "✅ 配置已更新"
echo ""
echo "📊 当前流式输出状态:"
jq '{
    global: .streaming,
    agents: .agents | to_entries | map({key: .key, streaming: .value.streaming})
}' "$CONFIG_FILE"

echo ""
echo "💡 提示:"
echo "  - OpenClaw 支持热重载配置,无需重启 Gateway"
echo "  - 新配置会在下次会话自动生效"
echo "  - 如需立即生效,可向代理发送 /reset 重置会话"
echo "  - 配置备份已保存到: ${CONFIG_FILE}.backup.*"
