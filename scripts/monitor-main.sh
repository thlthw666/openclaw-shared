#!/bin/bash
# 集成所有监控组件的主监控脚本
# 统一管理健康检查、日志轮转、告警通知

OPENCLAW_DIR="/home/node/.openclaw"
SCRIPTS_DIR="$OPENCLAW_DIR/scripts"
MAIN_LOG="/tmp/openclaw/monitor-main.log"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [MONITOR] $1" | tee -a "$MAIN_LOG"
}

# 检查依赖脚本
check_dependencies() {
    local missingScripts=()
    
    if [ ! -f "$SCRIPTS_DIR/health-check.sh" ]; then
        missingScripts+=("health-check.sh")
    fi
    
    if [ ! -f "$SCRIPTS_DIR/log-rotation.sh" ]; then
        missingScripts+=("log-rotation.sh")
    fi
    
    if [ ! -f "$SCRIPTS_DIR/monitor-alert.sh" ]; then
        missingScripts+=("monitor-alert.sh")
    fi
    
    if [ ${#missingScripts[@]} -gt 0 ]; then
        echo -e "${RED}❌ 缺少依赖脚本: ${missingScripts[*]}${NC}"
        return 1
    fi
    
    return 0
}

# 执行健康检查
run_health_check() {
    log "执行健康检查..."
    
    if "$SCRIPTS_DIR/health-check.sh" status 2>/dev/null | grep -q "healthy"; then
        log "健康检查: 正常"
        echo -e "${GREEN}✅ 健康检查: 正常${NC}"
        return 0
    else
        log "健康检查: 异常"
        echo -e "${RED}❌ 健康检查: 异常${NC}"
        
        # 发送告警
        "$SCRIPTS_DIR/monitor-alert.sh" custom warning "系统异常" "OpenClaw 系统健康检查失败，需要人工介入检查"
        return 1
    fi
}

# 执行日志轮转
run_log_rotation() {
    log "检查日志轮转需求..."
    
    if "$SCRIPTS_DIR/log-rotation.sh" check 2>/dev/null; then
        log "日志轮转: 无需操作"
        echo -e "${GREEN}✅ 日志轮转: 无需操作${NC}"
    else
        log "日志轮转: 已执行"
        echo -e "${YELLOW}⚠️ 日志轮转: 已执行${NC}"
    fi
}

# 系统资源监控
monitor_system_resources() {
    # 检查内存使用
    local memory_usage=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    if [ "$memory_usage" -gt 85 ]; then
        log "内存使用率过高: ${memory_usage}%"
        echo -e "${YELLOW}⚠️ 内存使用: ${memory_usage}%${NC}"
        "$SCRIPTS_DIR/monitor-alert.sh" performance "内存" "$memory_usage" 85
    fi
    
    # 检查磁盘空间
    local disk_usage=$(df /home/node/.openclaw | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ "$disk_usage" -gt 80 ]; then
        log "磁盘使用率过高: ${disk_usage}%"
        echo -e "${YELLOW}⚠️ 磁盘使用: ${disk_usage}%${NC}"
        "$SCRIPTS_DIR/monitor-alert.sh" performance "磁盘" "$disk_usage" 80
    fi
}

# 主监控循环
main_monitor() {
    local interval="${1:-300}"  # 默认5分钟
    log "启动主监控循环，间隔 ${interval} 秒"
    
    while true; do
        echo -e "${BLUE}=== OpenClaw 主监控循环 ===${NC}"
        echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
        echo ""
        
        # 执行各项检查
        run_health_check
        echo ""
        
        run_log_rotation
        echo ""
        
        monitor_system_resources
        echo ""
        
        log "监控循环完成，等待 ${interval} 秒..."
        echo "等待 ${interval} 秒..."
        echo ""
        
        sleep "$interval"
    done
}

# 一次完整检查
single_check() {
    echo -e "${BLUE}=== OpenClau 单次完整检查 ===${NC}"
    echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
    echo ""
    
    # 依赖检查
    if ! check_dependencies; then
        echo -e "${RED}❌ 依赖检查失败${NC}"
        return 1
    fi
    
    echo -e "${GREEN}✅ 依赖检查通过${NC}"
    echo ""
    
    # 执行各项检查
    local healthResult=0
    run_health_check || healthResult=1
    echo ""
    
    run_log_rotation
    echo ""
    
    monitor_system_resources
    echo ""
    
    # 总体状态
    if [ $healthResult -eq 0 ]; then
        echo -e "${GREEN}🎉 系统整体状态: 正常${NC}"
        log "单次检查完成: 正常"
        return 0
    else
        echo -e "${RED}⚠️ 系统整体状态: 需要关注${NC}"
        log "单次检查完成: 异常"
        return 1
    fi
}

# 初始化监控环境
init_monitoring() {
    log "初始化监控环境..."
    
    # 创建必要目录
    mkdir -p /tmp/openclaw
    mkdir -p "$OPENCLAW_DIR/monitoring"
    mkdir -p "$OPENCLAW_DIR/logs"
    
    # 创建配置文件
    "$SCRIPTS_DIR/monitor-alert.sh" config
    
    # 测试功能
    echo "测试监控组件..."
    single_check
    
    log "监控环境初始化完成"
}

# 设置定时监控
setup_cron_monitoring() {
    log "设置定时监控任务..."
    
    # 创建 OpenClaw cron 任务
    cat > /home/node/.openclaw/cron/main-monitor-cron.json << 'EOF'
{
  "name": "OpenClaw 主监控任务",
  "schedule": {
    "kind": "cron",
    "expr": "*/5 * * * *",
    "tz": "Asia/Shanghai"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "执行主监控: run /home/node/.openclaw/scripts/monitor-main.sh single_check"
  },
  "sessionTarget": "main",
  "enabled": true
}
EOF
    
    echo "✅ 定时监控任务已配置："
    echo "   - 执行频率: 每5分钟"
    echo "   - 监控命令: /home/node/.openclaw/scripts/monitor-main.sh single_check"
    echo "   - 配置文件: /home/node/.openclaw/cron/main-monitor-cron.json"
    echo ""
    echo "添加到 OpenClaw cron:"
    echo "   openclaw cron add /home/node/.openclaw/cron/main-monitor-cron.json"
}

# 显示状态报告
show_status_report() {
    echo -e "${BLUE}=== OpenClaw 监控状态报告 ===${NC}"
    echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
    echo ""
    
    # 依赖状态
    echo -e "${BLUE}📋 依赖状态${NC}"
    if check_dependencies; then
        echo -e "${GREEN}✅ 所有依赖脚本存在${NC}"
    else
        echo -e "${RED}❌ 部分依赖脚本缺失${NC}"
    fi
    echo ""
    
    # 最新健康检查
    echo -e "${BLUE}🔍 最新健康检查${NC}"
    "$SCRIPTS_DIR/health-check.sh" check 2>/dev/null | grep -E "(✅|❌|⚠️|🎉|⚠️)" || echo "健康检查未执行"
    echo ""
    
    # 日志轮转状态
    echo -e "${BLUE}📝 日志轮转状态${NC}"
    "$SCRIPTS_DIR/log-rotation.sh" status 2>/dev/null | grep -E "(当前日志|磁盘使用)" || echo "日志轮转状态未知"
    echo ""
    
    # 配置文件状态
    echo -e "${BLUE}⚙️ 配置状态${NC}"
    if [ -f "$OPENCLAW_DIR/monitoring/alert-config.json" ]; then
        echo -e "${GREEN}✅ 告警配置文件存在${NC}"
    else
        echo -e "${YELLOW}⚠️ 告警配置文件缺失${NC}"
    fi
    echo ""
    
    # 最近的监控日志
    echo -e "${BLUE}📊 最近监控日志${NC}"
    if [ -f "$MAIN_LOG" ]; then
        echo "最近 3 条监控记录："
        tail -3 "$MAIN_LOG" | sed 's/^/  /'
    else
        echo "无监控日志记录"
    fi
}

# 主函数
main() {
    case "${1:-help}" in
        "init")
            init_monitoring
            ;;
        "check")
            single_check
            ;;
        "monitor")
            main_monitor "$2"
            ;;
        "setup-cron")
            setup_cron_monitoring
            ;;
        "status")
            show_status_report
            ;;
        "test-alerts")
            "$SCRIPTS_DIR/monitor-alert.sh" test
            ;;
        "help"|*)
            echo "OpenClau 完整监控管理工具"
            echo ""
            echo "用法: $0 [命令] [参数...]"
            echo ""
            echo "命令:"
            echo "  init                     初始化监控环境"
            echo "  check                    执行一次完整检查"
            echo "  monitor [秒数]           启动持续监控 (默认300秒)"
            echo "  setup-cron              设置定时监控任务"
            echo "  status                  显示监控状态报告"
            echo "  test-alerts             测试告警功能"
            echo ""
            echo "建议使用流程:"
            echo "  1. $0 init              # 初始化"
            echo "  2. $0 setup-cron         # 设置定时任务"
            echo "  3. $0 status            # 检查状态"
            echo ""
            echo "手动检查:"
            echo "  $0 check                # 单次检查"
            echo "  $0 monitor 60           # 每分钟监控"
            ;;
    esac
}

main "$@"