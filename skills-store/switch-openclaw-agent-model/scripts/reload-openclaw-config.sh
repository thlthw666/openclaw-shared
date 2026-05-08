#!/bin/bash
# reload-openclaw-config.sh
# 热重载 OpenClaw Gateway 配置文件

CONFIG_FILE="$HOME/.openclaw/config/openclaw.json"
BACKUP_FILE="$CONFIG_FILE.backup"

# 验证 JSON 语法
if ! jq . "$CONFIG_FILE" > /dev/null 2>&1; then
    echo "❌ 配置文件 JSON 语法错误"
    exit 1
fi

# 查找 Gateway 进程
GATEWAY_PID=$(ps aux | grep openclaw-gateway | grep -v grep | awk '{print $2}')

if [ -z "$GATEWAY_PID" ]; then
    echo "❌ 未找到 Gateway 进程"
    exit 1
fi

# 发送 HUP 信号
kill -HUP "$GATEWAY_PID"
echo "✅ 配置已重载（PID: $GATEWAY_PID）"