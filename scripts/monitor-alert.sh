#!/bin/bash
# OpenClaw 监控告警脚本
# 集成多种告警方式，支持飞书、邮件、系统日志等

OPENCLAW_DIR="/home/node/.openclaw"
LOG_FILE="/tmp/openclaw/monitor-alert.log"
ALERT_CONFIG_FILE="$OPENCLAW_DIR/monitoring/alert-config.json"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 加载配置
load_config() {
    if [ -f "$ALERT_CONFIG_FILE" ]; then
        echo "加载告警配置: $ALERT_CONFIG_FILE"
        # 这里可以解析 JSON 配置文件
    fi
}

# 日志记录
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [ALERT] $1" >> "$LOG_FILE"
}

# 发送飞书告警
send_feishu_alert() {
    local title="$1"
    local message="$2"
    local webhook_url="${FEISHU_WEBHOOK_URL}"
    
    if [ -n "$webhook_url" ]; then
        local payload=$(cat <<EOF
{
    "msg_type": "interactive",
    "card": {
        "config": {
            "wide_screen_mode": true
        },
        "header": {
            "title": {
                "tag": "plain_text",
                "content": "$title"
            },
            "template": "red"
        },
        "elements": [
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": "$message"
                }
            },
            {
                "tag": "div",
                "text": {
                    "tag": "plain_text",
                    "content": "$(date '+%Y-%m-%d %H:%M:%S')"
                }
            }
        ]
    }
}
EOF
        )
        
        curl -s -X POST "$webhook_url" \
             -H "Content-Type: application/json" \
             -d "$payload" >/dev/null 2>&1
        
        log "飞书告警已发送: $title"
    else
        log "飞书 Webhook URL 未配置，跳过飞书告警"
    fi
}

# 发送邮件告警
send_email_alert() {
    local subject="$1"
    local content="$2"
    local to_email="${ALERT_EMAIL_TO}"
    
    if command -v mail >/dev/null 2>&1 && [ -n "$to_email" ]; then
        echo "$content" | mail -s "$subject" "$to_email"
        log "邮件告警已发送: $subject"
    else
        log "邮件告警不可用或未配置收件人"
    fi
}

# 发送系统日志告警
send_syslog_alert() {
    local priority="user.alert"
    local message="OpenClaw Alert: $1"
    
    if command -v logger >/dev/null 2>&1; then
        logger -p "$priority" "$message"
        log "系统日志告警已发送"
    fi
}

# 创建告警配置文件
create_alert_config() {
    mkdir -p "$(dirname "$ALERT_CONFIG_FILE")"
    
    cat > "$ALERT_CONFIG_FILE" << 'EOF'
{
    "alerting": {
        "enabled": true,
        "channels": {
            "feishu": {
                "enabled": true,
                "webhook_url": "${FEISHU_WEBHOOK_URL}",
                "on_failure": true,
                "on_recovery": true
            },
            "email": {
                "enabled": false,
                "to": "${ALERT_EMAIL_TO}",
                "smtp_server": "${SMTP_SERVER}",
                "smtp_port": 587,
                "username": "${SMTP_USERNAME}",
                "password": "${SMTP_PASSWORD}"
            },
            "syslog": {
                "enabled": true,
                "facility": "user",
                "priority": "alert"
            }
        },
        "rules": {
            "service_down": {
                "threshold": 2,
                "cooldown": 300
            },
            "high_memory": {
                "threshold": 85,
                "cooldown": 600
            },
            "disk_space": {
                "threshold": 80,
                "cooldown": 900
            }
        }
    }
}
EOF
    
    echo "告警配置文件已创建: $ALERT_CONFIG_FILE"
}

# 发送告警消息
send_alert() {
    local alert_type="$1"
    local severity="$2"
    local title="$3"
    local message="$4"
    
    log "发送告警: $title"
    
    case "$severity" in
        "critical")
            # 严重告警 - 发送所有渠道
            send_feishu_alert "🚨 $title" "$message"
            send_email_alert "[CRITICAL] $title" "$message"
            send_syslog_alert "$title: $message"
            ;;
        "warning")
            # 警告告警 - 发送飞书和系统日志
            send_feishu_alert "⚠️ $title" "$message"
            send_syslog_alert "$title: $message"
            ;;
        "info")
            # 信息告警 - 仅记录日志
            log "INFO: $title - $message"
            ;;
    esac
}

# 性能监控告警
performance_alert() {
    local metric="$1"
    local value="$2"
    local threshold="$3"
    
    if [ "$value" -gt "$threshold" ]; then
        send_alert "performance" "warning" "性能告警: $metric" \
            "- 指标: $metric\n- 当前值: $value%\n- 阈值: $threshold%\n- 建议检查系统资源"
    fi
}

# 服务故障告警
service_down_alert() {
    local service="$1"
    local duration="$2"
    
    if [ "$duration" -gt 60 ]; then  # 超过1分钟
        send_alert "service" "critical" "服务故障: $service" \
            "- 服务: $service\n- 故障时长: ${duration}秒\n- 影响功能: 系统正常运行\n- 建议立即检查服务状态"
    fi
}

# 服务恢复告警
service_recovery_alert() {
    local service="$1"
    local downtime="$2"
    
    send_alert "recovery" "info" "服务恢复: $service" \
        "- 服务: $service\n- 恢复时间: $(date '+%Y-%m-%d %H:%M:%S')\n- 故障时长: ${downtime}秒\n- 系统已恢复正常"
}

# 测试告警功能
test_alerts() {
    echo "测试告警功能..."
    
    send_alert "test" "info" "测试信息告警" "这是一条测试信息告警"
    sleep 2
    send_alert "test" "warning" "测试警告告警" "这是一条测试警告告警"
    sleep 2
    send_alert "test" "critical" "测试严重告警" "这是一条测试严重告警"
    
    echo "告警测试完成，请检查相应的通知渠道"
}

# 主函数
main() {
    load_config
    
    case "${1:-help}" in
        "config")
            create_alert_config
            ;;
        "test")
            test_alerts
            ;;
        "service-down")
            service_down_alert "$2" "$3"
            ;;
        "service-recovery")
            service_recovery_alert "$2" "$3"
            ;;
        "performance")
            performance_alert "$2" "$3" "$4"
            ;;
        "custom")
            local alert_type="${2:-info}"
            local severity="${3:-info}"
            local title="${4:-自定义告警}"
            local message="${5:-这是一条自定义告警消息}"
            send_alert "$alert_type" "$severity" "$title" "$message"
            ;;
        "help"|*)
            echo "OpenClaw 监控告警工具"
            echo ""
            echo "用法: $0 [命令] [参数...]"
            echo ""
            echo "命令:"
            echo "  config                           创建告警配置文件"
            echo "  test                             测试告警功能"
            echo "  service-down <服务名> <时长>      发送服务故障告警"
            echo "  service-recovery <服务名> <时长>  发送服务恢复告警"
            echo "  performance <指标> <当前值> <阈值> 发送性能告警"
            echo "  custom <类型> <级别> <标题> <消息> 发送自定义告警"
            echo ""
            echo "示例:"
            echo "  $0 config"
            echo "  $0 test"
            echo "  $0 service-down Gateway 120"
            echo "  $0 performance 内存 90 85"
            echo "  $0 custom warning 磁盘告警 \"磁盘使用率超过80%\""
            echo ""
            echo "环境变量:"
            echo "  FEISHU_WEBHOOK_URL  飞书机器人 Webhook URL"
            echo "  ALERT_EMAIL_TO       告警邮件收件人地址"
            ;;
    esac
}

main "$@"