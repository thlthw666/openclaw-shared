#!/bin/bash
# OpenClaw 健康检查脚本
# 检查系统各组件状态，自动恢复异常服务

OPENCLAW_DIR="/home/node/.openclaw"
LOG_FILE="/tmp/openclaw/health-check.log"
ALERT_THRESHOLD=3  # 连续失败3次告警
COUNTER_FILE="/tmp/health-counter.txt"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [HEALTH] $1" | tee -a "$LOG_FILE"
}

# 计数器管理
get_counter() {
    if [ -f "$COUNTER_FILE" ]; then
        echo $(cat "$COUNTER_FILE")
    else
        echo 0
    fi
}

increment_counter() {
    local count=$(get_counter)
    echo $((count + 1)) > "$COUNTER_FILE"
}

reset_counter() {
    echo 0 > "$COUNTER_FILE"
}

# 检查进程状态
check_process() {
    local process_name="$1"
    local pid=$(pgrep -f "$process_name" | head -1)
    
    if [ -n "$pid" ]; then
        echo -e "${GREEN}✅ $process_name${NC} (PID: $pid)"
        return 0
    else
        echo -e "${RED}❌ $process_name${NC} (未运行)"
        return 1
    fi
}

# 检查端口监听 (使用 curl 替代 netstat)
check_port() {
    local port="$1"
    local service="$2"
    
    if command -v curl >/dev/null 2>&1; then
        if curl -s --connect-timeout 3 "http://127.0.0.1:$port/" >/dev/null 2>&1; then
            echo -e "${GREEN}✅ $service${NC} (端口 $port)"
            return 0
        else
            echo -e "${RED}❌ $service${NC} (端口 $port 未响应)"
            return 1
        fi
    else
        # 如果没有 curl，使用 telnet 或 nc 检查
        if timeout 3 bash -c "</dev/tcp/127.0.0.1/$port" 2>/dev/null; then
            echo -e "${GREEN}✅ $service${NC} (端口 $port)"
            return 0
        else
            echo -e "${RED}❌ $service${NC} (端口 $port 未监听)"
            return 1
        fi
    fi
}

# 检查API健康状态
check_api_health() {
    local url="$1"
    local service="$2"
    
    if command -v curl >/dev/null 2>&1; then
        if curl -s --connect-timeout 5 "$url" >/dev/null 2>&1; then
            echo -e "${GREEN}✅ $service${NC} (API 正常)"
            return 0
        else
            echo -e "${RED}❌ $service${NC} (API 异常)"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠️  curl 不可用，跳过 $service API 检查${NC}"
        return 0
    fi
}

# 检查磁盘空间
check_disk_space() {
    local usage=$(df /home/node/.openclaw | awk 'NR==2 {print $5}' | sed 's/%//')
    local threshold=80
    
    if [ "$usage" -lt "$threshold" ]; then
        echo -e "${GREEN}✅ 磁盘空间${NC} (使用 ${usage}%)"
        return 0
    else
        echo -e "${RED}❌ 磁盘空间${NC} (使用 ${usage}% > ${threshold}%)"
        return 1
    fi
}

# 检查内存使用
check_memory() {
    local usage=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    local threshold=85
    
    if [ "$usage" -lt "$threshold" ]; then
        echo -e "${GREEN}✅ 内存使用${NC} (使用 ${usage}%)"
        return 0
    else
        echo -e "${YELLOW}⚠️  内存使用${NC} (使用 ${usage}% > ${threshold}%)"
        return 0  # 内存告警但不影响整体健康状态
    fi
}

# 检查负载
check_load() {
    local load=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
    local threshold=2.0
    
    if [ "$(echo "$load < $threshold" | awk '{print ($1 < $2)}')" = "1" ]; then
        echo -e "${GREEN}✅ 系统负载${NC} (${load})"
        return 0
    else
        echo -e "${YELLOW}⚠️  系统负载${NC} (${load} > ${threshold})"
        return 0  # 负载告警但不影响整体健康状态
    fi
}

# 自动恢复服务
auto_recovery() {
    log "检测到异常，开始自动恢复..."
    
    # 重启 OpenClaw 主进程
    if ! pgrep -f "openclaw" >/dev/null; then
        log "重启 OpenClaw 主进程..."
        cd /home/node && nohup openclaw > /tmp/openclaw-restart.log 2>&1 &
        sleep 5
    fi
    
    # 重启 Gateway
    if ! netstat -tuln 2>/dev/null | grep -q ":18789 "; then
        log "重启 OpenClaw Gateway..."
        cd /home/node && nohup openclaw gateway > /tmp/openclaw-gateway-restart.log 2>&1 &
        sleep 5
    fi
    
    log "自动恢复完成"
}

# 发送告警
send_alert() {
    local count=$(get_counter)
    if [ "$count" -ge "$ALERT_THRESHOLD" ]; then
        log "🚨 健康检查连续失败 $count 次，发送告警"
        
        # 这里可以添加各种告警方式
        # 1. 飞书消息
        # 2. 邮件通知  
        # 3. 系统日志
        
        echo "🚨 OpenClaw 健康检查告警：连续失败 $count 次" >> /tmp/alert.log
        reset_counter
    fi
}

# 主健康检查函数
main_health_check() {
    local overall_status=0
    
    log "开始健康检查..."
    echo -e "${BLUE}=== OpenClaw 健康检查报告 ===${NC}"
    echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
    echo ""
    
    # 进程检查
    echo -e "${BLUE}🔧 进程状态${NC}"
    check_process "openclaw" || overall_status=1
    check_process "openclaw-gateway" || overall_status=1
    echo ""
    
    # 端口检查
    echo -e "${BLUE}🌐 网络服务${NC}"
    check_port 18789 "Gateway" || overall_status=1
    echo ""
    
    # API 检查
    echo -e "${BLUE}📡 API 状态${NC}"
    check_api_health "ws://127.0.0.1:18789" "Gateway WebSocket" || overall_status=1
    echo ""
    
    # 系统资源检查
    echo -e "${BLUE}💻 系统资源${NC}"
    check_disk_space || overall_status=1
    check_memory
    check_load
    echo ""
    
    # 飞书连接检查（如果有配置）
    echo -e "${BLUE}📱 外部服务${NC}"
    if pgrep -f "feishu" >/dev/null; then
        echo -e "${GREEN}✅ 飞书连接${NC}"
    else
        echo -e "${YELLOW}⚠️  飞书连接${NC} (状态未知)"
    fi
    echo ""
    
    # 总体状态
    if [ $overall_status -eq 0 ]; then
        echo -e "${GREEN}🎉 系统健康状态：正常${NC}"
        log "健康检查通过"
        reset_counter
        return 0
    else
        echo -e "${RED}⚠️  系统健康状态：异常${NC}"
        log "健康检查发现异常"
        increment_counter
        
        # 自动恢复
        if [ $(get_counter) -le 2 ]; then
            auto_recovery
        fi
        
        send_alert
        return 1
    fi
}

# 命令行处理
case "${1:-check}" in
    "check")
        main_health_check
        ;;
    "status")
        # 简化状态输出
        if main_health_check >/dev/null 2>&1; then
            echo "healthy"
        else
            echo "unhealthy"
        fi
        ;;
    "reset")
        reset_counter
        echo "计数器已重置"
        ;;
    "monitor")
        # 持续监控模式
        echo "开始持续健康检查 (每60秒一次)，按 Ctrl+C 停止..."
        while true; do
            main_health_check
            echo ""
            sleep 60
        done
        ;;
    *)
        echo "用法: $0 [check|status|reset|monitor]"
        echo "  check   - 执行一次健康检查 (默认)"
        echo "  status  - 输出简化状态 (healthy/unhealthy)"
        echo "  reset   - 重置失败计数器"
        echo "  monitor - 持续监控模式"
        exit 1
        ;;
esac