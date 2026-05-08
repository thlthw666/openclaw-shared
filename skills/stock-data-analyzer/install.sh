#!/bin/bash

# A股股票数据工具安装脚本

echo "🚀 A股股票数据工具安装"
echo "========================"

# 检查Python版本
echo "🐍 检查Python版本..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ 需要Python 3.6+ 版本"
    exit 1
fi

# 安装依赖包
echo "📦 安装Python依赖包..."
pip3 install requests pandas numpy

# 安装AkShare (推荐方案)
echo "🏆 安装AkShare股票数据库..."
pip3 install akshare

# 创建启动脚本
echo "🔗 创建启动快捷方式..."
cat > ~/.local/bin/stocks << 'EOF'
#!/bin/bash
cd /root/.openclaw/skills/stock-data-analyzer
python3 stock-tools.py "$@"
EOF

chmod +x ~/.local/bin/stocks

# 创建监控脚本
cat > ~/.local/bin/stock-watch << 'EOF'
#!/bin/bash
cd /root/.openclaw/skills/stock-data-analyzer
python3 stock-tools.py watch "$@"
EOF

chmod +x ~/.local/bin/stock-watch

# 确保~/bin在PATH中
mkdir -p ~/.local/bin
if ! echo $PATH | grep -q "$HOME/.local/bin"; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
fi

echo ""
echo "✅ 安装完成！"
echo ""
echo "🎯 使用方法:"
echo "  stocks 000001 600519     # 获取实时行情"
echo "  stocks                    # 显示热门股票"  
echo "  stock-watch 000001 600519 # 监控股票"
echo "  stock-watch 000001 60    # 每60秒监控"
echo ""
echo "📊 支持的股票代码格式:"
echo "  000001 - 深圳主板"
echo "  002xxx - 深圳中小板" 
echo "  300xxx - 深圳创业板"
echo "  600xxx - 上海主板"
echo "  688xxx - 上海科创板"