#!/bin/bash
# Skill Seeker 安装和使用脚本

set -e

echo "🚀 Skill Seeker 安装向导"
echo "=========================="
echo ""

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到python3"
    echo "请先安装Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python版本: $PYTHON_VERSION"

# 检查pip
if ! command -v pip &> /dev/null && ! command -v pip3 &> /dev/null; then
    echo "❌ 错误：未找到pip"
    echo "请先安装pip"
    exit 1
fi

PIP_CMD=$(command -v pip3 || command -v pip)
echo "✅ pip路径: $PIP_CMD"
echo ""

# 选择安装方式
echo "选择安装方式："
echo "1) 基础安装（仅Claude支持）"
echo "2) 安装Gemini支持"
echo "3) 安装OpenAI支持"
echo "4) 安装所有平台（推荐）"
echo ""
read -p "请选择 [1-4]: " choice

case $choice in
    1)
        echo "📦 安装基础版本..."
        $PIP_CMD install skill-seekers
        ;;
    2)
        echo "📦 安装Gemini支持..."
        $PIP_CMD install skill-seekers[gemini]
        ;;
    3)
        echo "📦 安装OpenAI支持..."
        $PIP_CMD install skill-seekers[openai]
        ;;
    4)
        echo "📦 安装所有平台..."
        $PIP_CMD install skill-seekers[all-llms]
        ;;
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac

echo ""
echo "✅ 安装完成！"
echo ""

# 验证安装
if command -v skill-seekers &> /dev/null; then
    echo "✅ skill-seekers命令可用"
    skill-seekers --version
else
    echo "⚠️ 警告：skill-seekers命令未找到"
    echo "可能需要添加到PATH或使用：python3 -m skill_seekers"
fi

echo ""
echo "📖 快速开始："
echo ""
echo "# 交互式模式"
echo "skill-seekers scrape --interactive"
echo ""
echo "# 使用预设配置"
echo "skill-seekers scrape --config configs/react.json"
echo ""
echo "# 快速命令"
echo "skill-seekers scrape --name myproject --url https://docs.myproject.org/"
echo ""
echo "查看 QUICKSTART.md 获取完整指南"
