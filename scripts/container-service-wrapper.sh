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
