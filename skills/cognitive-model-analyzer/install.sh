#!/bin/bash
# Cognitive Model Analyzer Installation Script

echo "🧠 安装认知模型分析器..."
echo "====================================="

# Create necessary directories
mkdir -p examples
mkdir -p templates
mkdir -p scripts

# Make main analyzer executable
chmod +x cognitive_analyzer.py

# Test the installation
echo "🧪 测试安装..."
python3 cognitive_analyzer.py "测试问题" > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "✅ 安装成功！"
    echo ""
    echo "🚀 快速开始:"
    echo "python3 cognitive_analyzer.py '你的问题'"
    echo ""
    echo "📚 查看文档:"
    echo "cat SKILL.md"
else
    echo "❌ 安装失败，请检查Python3环境"
fi

echo "🎉 认知模型分析器安装完成！"