#!/bin/bash
# OpenClaw systemd 服务配置脚本
# 适用于容器外的完整系统环境

echo "=== OpenClaw systemd 服务配置 ==="

# 检查 systemd 用户服务可用性
if ! systemctl --user status >/dev/null 2>&1; then
    echo "⚠️  systemd 用户服务不可用 (容器环境)"
    echo "📋 替代方案："
    echo "   1. 使用 supervisor 管理进程"
    echo "   2. 使用 Docker 重启策略"  
    echo "   3. 使用 nohup + screen 手动管理"
    echo ""
    echo "✅ 创建配置文件（供容器外环境使用）："
else
    echo "✅ systemd 用户服务可用，开始配置..."
fi

# 创建 OpenClaw 用户服务文件
cat > /home/node/.openclaw/systemd/openclaw.service << 'EOF'
[Unit]
Description=OpenClaw AI Assistant
Documentation=https://docs.openclaw.ai
After=network.target

[Service]
Type=simple
User=node
Group=node
WorkingDirectory=/home/node
Environment=NODE_ENV=production
Environment=PATH=/usr/bin:/usr/local/bin
ExecStart=/usr/local/bin/openclaw
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=openclaw

# 资源限制
LimitNOFILE=65536
MemoryMax=2G
CPUQuota=200%

# 安全设置
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/home/node/.openclaw/tmp /home/node/.openclaw/logs /tmp

[Install]
WantedBy=default.target
EOF

# 创建 Gateway 服务文件
cat > /home/node/.openclaw/systemd/openclaw-gateway.service << 'EOF'
[Unit]
Description=OpenClaw Gateway Service
Documentation=https://docs.openclaw.ai
After=network.target openclaw.service
Requires=openclaw.service

[Service]
Type=simple
User=node
Group=node
WorkingDirectory=/home/node
Environment=NODE_ENV=production
Environment=PATH=/usr/bin:/usr/local/bin
ExecStart=/usr/local/bin/openclaw gateway
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=openclaw-gateway

# 资源限制
LimitNOFILE=65536
MemoryMax=1G
CPUQuota=100%

# 网络权限
AmbientCapabilities=CAP_NET_BIND_SERVICE

# 安全设置
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/home/node/.openclaw/tmp /home/node/.openclaw/logs /tmp

[Install]
WantedBy=default.target
EOF

echo "✅ systemd 服务文件已创建："
echo "   - /home/node/.openclaw/systemd/openclaw.service"
echo "   - /home/node/.openclaw/systemd/openclaw-gateway.service"

# 创建启用脚本
cat > /home/node/.openclaw/scripts/install-systemd-services.sh << 'EOF'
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
EOF

chmod +x /home/node/.openclaw/scripts/install-systemd-services.sh

# 创建容器环境的替代方案
cat > /home/node/.openclaw/scripts/container-service-wrapper.sh << 'EOF'
#!/bin/bash
# 容器环境下的服务管理脚本

OPENCLAW_DIR="/home/node/.openclaw"
PIDFILE="$OPENCLAW_DIR/tmp/openclaw.pid"
GATEWAY_PIDFILE="$OPENCLAW_DIR/tmp/openclaw-gateway.pid"

start_services() {
    echo "启动 OpenClaw 服务..."
    
    # 检查是否已运行
    if [ -f "$PIDFILE" ] && kill -0 $(cat "$PIDFILE") 2>/dev/null; then
        echo "OpenClaw 已在运行 (PID: $(cat $PIDFILE))"
    else
        nohup openclaw > /tmp/openclaw-service.log 2>&1 &
        echo $! > "$PIDFILE"
        echo "OpenClaw 已启动 (PID: $!)"
    fi
    
    # 启动 Gateway
    if [ -f "$GATEWAY_PIDFILE" ] && kill -0 $(cat "$GATEWAY_PIDFILE") 2>/dev/null; then
        echo "Gateway 已在运行 (PID: $(cat $GATEWAY_PIDFILE))"
    else
        nohup openclaw gateway > /tmp/openclaw-gateway.log 2>&1 &
        echo $! > "$GATEWAY_PIDFILE"
        echo "Gateway 已启动 (PID: $!)"
    fi
}

stop_services() {
    echo "停止 OpenClaw 服务..."
    
    if [ -f "$PIDFILE" ]; then
        PID=$(cat "$PIDFILE")
        if kill -0 "$PID" 2>/dev/null; then
            kill "$PID"
            rm -f "$PIDFILE"
            echo "OpenClaw 已停止 (PID: $PID)"
        fi
    fi
    
    if [ -f "$GATEWAY_PIDFILE" ]; then
        PID=$(cat "$GATEWAY_PIDFILE")
        if kill -0 "$PID" 2>/dev/null; then
            kill "$PID"
            rm -f "$GATEWAY_PIDFILE"
            echo "Gateway 已停止 (PID: $PID)"
        fi
    fi
}

status_services() {
    echo "=== OpenClaw 服务状态 ==="
    
    if [ -f "$PIDFILE" ] && kill -0 $(cat "$PIDFILE") 2>/dev/null; then
        echo "✅ OpenClaw: 运行中 (PID: $(cat $PIDFILE))"
    else
        echo "❌ OpenClaw: 未运行"
    fi
    
    if [ -f "$GATEWAY_PIDFILE" ] && kill -0 $(cat "$GATEWAY_PIDFILE") 2>/dev/null; then
        echo "✅ Gateway: 运行中 (PID: $(cat $GATEWAY_PIDFILE))"
    else
        echo "❌ Gateway: 未运行"
    fi
}

case "${1:-status}" in
    start)   start_services ;;
    stop)    stop_services ;;
    restart) stop_services; sleep 2; start_services ;;
    status)  status_services ;;
    *)       echo "用法: $0 [start|stop|restart|status]" ;;
esac
EOF

chmod +x /home/node/.openclaw/scripts/container-service-wrapper.sh

echo ""
echo "📋 完成 systemd 配置："
echo ""
echo "🔧 容器内环境 (当前)："
echo "   管理脚本: /home/node/.openclaw/scripts/container-service-wrapper.sh"
echo "   使用方法: ./scripts/container-service-wrapper.sh start|stop|restart|status"
echo ""
echo "🖥️  容器外环境 (离线可用)："
echo "   安装脚本: /home/node/.openclaw/scripts/install-systemd-services.sh"
echo "   配置文件: /home/node/.openclaw/systemd/*.service"