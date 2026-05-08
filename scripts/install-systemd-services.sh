#!/bin/bash
# 安装 OpenClaw systemd 服务脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENCLAW_DIR="$(dirname "$SCRIPT_DIR")"

echo "安装 OpenClaw systemd 服务..."

# 检查权限
if [ ! -w /etc/systemd/user/ ] 2>/dev/null; then
    echo "❌ 无法写入 /etc/systemd/user/ 目录"
    echo "请以适当权限运行此脚本"
    exit 1
fi

# 复制服务文件
cp "$OPENCLAW_DIR/systemd/openclaw.service" /etc/systemd/user/
cp "$OPENCLAW_DIR/systemd/openclaw-gateway.service" /etc/systemd/user/

# 重新加载 systemd
systemctl --user daemon-reload

# 启用并启动服务
systemctl --user enable openclaw
systemctl --user enable openclaw-gateway

echo "✅ 服务已安装并启用"
echo ""
echo "管理命令："
echo "  启动:   systemctl --user start openclaw"
echo "  停止:   systemctl --user stop openclaw"  
echo "  重启:   systemctl --user restart openclaw"
echo "  状态:   systemctl --user status openclaw"
echo "  日志:   journalctl --user -u openclaw -f"
