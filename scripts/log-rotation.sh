#!/bin/bash
# OpenClaw 日志轮转脚本
# 用于管理日志文件大小，防止磁盘空间耗尽

LOG_DIR="/tmp/openclaw"
MAX_SIZE="10M"     # 单个日志文件最大大小
MAX_FILES="7"      # 保留的日志文件数量
COMPRESS=true      # 是否压缩旧日志

cd "$LOG_DIR" || exit 1

# 检查当前日志文件大小
check_log_size() {
    local log_file="$1"
    if [ -f "$log_file" ]; then
        local size=$(du -b "$log_file" | cut -f1)
        local max_bytes=$(echo "$MAX_SIZE" | sed 's/M/*1024*1024/' | bc)
        
        if [ "$size" -gt "$max_bytes" ]; then
            return 0  # 需要轮转
        fi
    fi
    return 1  # 不需要轮转
}

# 轮转日志文件
rotate_log() {
    local log_file="$1"
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local rotated_file="${log_file%.log}_${timestamp}.log"
    
    echo "轮转日志文件: $log_file -> $rotated_file"
    
    # 移动当前日志
    mv "$log_file" "$rotated_file"
    
    # 压缩旧日志（如果启用）
    if [ "$COMPRESS" = true ]; then
        gzip "$rotated_file"
        rotated_file="${rotated_file}.gz"
    fi
    
    # 清理过期日志
    cleanup_old_logs
    
    # 创建新的日志文件（OpenClaw会自动创建）
    echo "日志轮转完成: $rotated_file"
}

# 清理过期日志
cleanup_old_logs() {
    echo "清理超过 $MAX_FILES 个的旧日志文件..."
    
    # 按修改时间排序，删除最旧的文件
    ls -t openclaw-*.log* 2>/dev/null | tail -n +$((MAX_FILES + 1)) | while read file; do
        echo "删除旧日志: $file"
        rm -f "$file"
    done
}

# 显示日志使用情况
show_log_status() {
    echo "=== OpenClaw 日志状态 ==="
    echo "日志目录: $LOG_DIR"
    echo "最大单文件大小: $MAX_SIZE"
    echo "保留文件数量: $MAX_FILES"
    echo "压缩: $COMPRESS"
    echo ""
    
    echo "当前日志文件:"
    ls -lh openclaw-*.log* 2>/dev/null || echo "无日志文件"
    echo ""
    
    echo "磁盘使用情况:"
    du -sh "$LOG_DIR"
}

# 主函数
main() {
    case "${1:-check}" in
        "check")
            # 检查当日日志是否需要轮转
            today_log="$(date +%Y-%m-%d).log"
            current_log="openclaw-$today_log"
            
            if check_log_size "$current_log"; then
                rotate_log "$current_log"
            fi
            ;;
        "rotate")
            # 强制轮转当天日志
            today_log="$(date +%Y-%m-%d).log"
            current_log="openclaw-$today_log"
            rotate_log "$current_log"
            ;;
        "cleanup")
            # 仅清理旧日志
            cleanup_old_logs
            ;;
        "status")
            # 显示日志状态
            show_log_status
            ;;
        *)
            echo "用法: $0 [check|rotate|cleanup|status]"
            echo "  check   - 检查并轮转过大日志（默认）"
            echo "  rotate  - 强制轮转当前日志"
            echo "  cleanup - 清理旧日志文件"
            echo "  status  - 显示日志状态"
            exit 1
            ;;
    esac
}

main "$@"