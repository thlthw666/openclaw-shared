#!/bin/bash
# TrendRadar-Style 热点智能聚合器
# 完整复刻TrendRadar的安装和测试脚本

set -e

echo "🔥 TrendRadar-Style 热点智能聚合器"
echo "📁 完全复刻TrendRadar核心功能的OpenClaw技能"
echo ""

# 检查当前目录
if [ ! -f "SKILL.md" ]; then
    echo "❌ 请在技能根目录运行此脚本"
    exit 1
fi

# 安装依赖
echo "📦 安装Python依赖..."
pip install -r requirements.txt

# 运行安装脚本
echo "🔧 运行安装脚本..."
python setup.py

# 创建测试配置
echo "⚙️  创建测试配置..."
cat > .env.test << EOF
# 测试环境配置
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/test
DINGTALK_WEBHOOK_URL=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
EMAIL_FROM=
EMAIL_PASSWORD=
EMAIL_TO=
EOF

# 运行快速测试
echo "🧪 运行快速测试..."

# 测试1: 导入模块
echo "  📋 测试模块导入..."
python -c "
import sys
sys.path.append('.')
from core.aggregator import TrendAggregator
from core.analyzer import TrendAnalyzer
from core.pusher import SmartPushSystem
print('  ✅ 核心模块导入成功')
"

# 测试2: 配置文件
echo "  📋 测试配置文件..."
python -c "
import yaml
with open('config/platforms.yaml', 'r') as f:
    config = yaml.safe_load(f)
print(f'  ✅ 平台配置加载成功，包含 {len(config.get(\"platforms\", {}))} 个分类')
"

# 测试3: 数据库初始化
echo "  📋 测试数据库..."
python -c "
from core.aggregator import TrendAggregator
try:
    aggregator = TrendAggregator()
    print('  ✅ 数据库初始化成功')
except Exception as e:
    print(f'  ❌ 数据库初始化失败: {e}')
"

# 测试4: CLI工具
echo "  📋 测试CLI工具..."
python cli/trend_aggregator_cli.py --help > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ CLI工具正常"
else
    echo "  ❌ CLI工具异常"
fi

echo ""
echo "🎉 技能安装和测试完成！"
echo ""
echo "📋 下一步操作："
echo "1. 编辑 .env 文件配置推送渠道"
echo "2. 运行: python cli/trend_aggregator_cli.py start --mode current"
echo "3. 查看帮助: python cli/trend_aggregator_cli.py --help"
echo ""
echo "🌟 完全复刻TrendRadar，为OpenClaw生态深度定制！"