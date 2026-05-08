#!/bin/bash
# 微信公众号文章读取 - 统一入口
# 自动执行技能链：Node.js → Python → 报告失败

URL="$1"
TRACKER="/root/.openclaw/shared-memory/rule-enforcement/skill_tracker.py"
STATUS_DIR="/root/.openclaw/skills/wechat-reader"

if [ -z "$URL" ]; then
    echo "用法: wechat-read.sh <微信文章URL>"
    exit 1
fi

echo "📱 微信文章读取技能链"
echo "========================"

# Step 1: Node.js 版本
echo ""
echo "Step 1: Node.js 版本..."
NODE_RESULT=$(cd ~/.openclaw/skills/wechat-reader && node main.js read "$URL" 2>&1)
NODE_EXIT=$?

if echo "$NODE_RESULT" | grep -q "📰 标题"; then
    echo "✅ Node.js 版本成功"
    python3 "$TRACKER" wechat-reader success "Node.js版本成功" 2>/dev/null
    echo "$NODE_RESULT"
    exit 0
elif echo "$NODE_RESULT" | grep -q "无法获取\|验证\|异常"; then
    echo "⚠️ Node.js 版本失败，尝试 Fallback..."
    python3 "$TRACKER" wechat-reader false "Node.js失败，切换Python" 2>/dev/null
    
    # Step 2: Python Fallback
    echo ""
    echo "Step 2: Python Fallback 版本..."
    PY_RESULT=$(cd ~/.openclaw/skills/wechat-reader && python3 wechat_article_reader.py "$URL" 2>&1)
    PY_EXIT=$?
    
    if echo "$PY_RESULT" | grep -q "📰 标题"; then
        echo "✅ Python Fallback 版本成功"
        python3 "$TRACKER" wechat-reader success "Python fallback成功" 2>/dev/null
        echo "$PY_RESULT"
        exit 0
    else
        echo "❌ Python Fallback 版本也失败"
        python3 "$TRACKER" wechat-reader false "Python fallback也失败" 2>/dev/null
        echo ""
        echo "=========================================="
        echo "📋 失败报告："
        echo "URL: $URL"
        echo "Node.js 结果: $NODE_RESULT"
        echo "Python 结果: $PY_RESULT"
        echo ""
        echo "💡 建议：请提供文章内容或标题"
        exit 1
    fi
else
    echo "❌ Node.js 版本未知错误"
    python3 "$TRACKER" wechat-reader false "未知错误" 2>/dev/null
    echo "$NODE_RESULT"
    exit 1
fi
