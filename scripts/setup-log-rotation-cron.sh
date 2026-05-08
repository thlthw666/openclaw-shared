#!/bin/bash
# 日志轮转配置说明
# 注意：当前容器环境中没有 crontab，使用 OpenClaw cron 功能替代

echo "=== OpenClaw 日志轮转配置说明 ==="
echo ""
echo "由于容器环境限制，建议使用 OpenClaw 内置的 cron 功能："
echo ""

# 创建 cron 任务配置
cat > /home/node/.openclaw/cron/log-rotation-cron.json << 'EOF'
{
  "name": "OpenClaw 日志轮转",
  "schedule": {
    "kind": "cron",
    "expr": "0 */6 * * *",
    "tz": "Asia/Shanghai"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "执行日志轮转检查：run /home/node/.openclaw/scripts/log-rotation.sh check"
  },
  "sessionTarget": "main",
  "enabled": true
}
EOF

echo "1. OpenClaw Cron 配置已准备："
echo "   - 执行时间：每6小时 (00:00, 06:00, 12:00, 18:00)"
echo "   - 任务脚本：/home/node/.openclaw/scripts/log-rotation.sh check"
echo "   - 配置文件：/home/node/.openclaw/cron/log-rotation-cron.json"
echo ""
echo "2. 手动添加到 OpenClaw cron："
echo "   使用 'openclaw cron add /home/node/.openclaw/cron/log-rotation-cron.json'"
echo ""
echo "3. 备用方案 - 手动触发："
echo "   直接执行：bash /home/node/.openclaw/scripts/log-rotation.sh check"
echo ""
echo "4. 日志轮转策略："
echo "   - 单个文件最大：10MB"
echo "   - 保留文件数：7个"
echo "   - 自动压缩：是"
echo "   - 清理频率：每6小时检查"