#!/bin/bash
# 为所有代理部署记忆防护机制

# 定义代理列表
AGENTS=(
    "general-agent"
    "trend-agent"
    "stock-analyst-agent"
    "writer-agent"
    "cognitive-agent"
    "tech-explorer-agent"
)

# 源脚本路径
SOURCE_DIR="$HOME/openclaw/agents/general-agent/scripts"

# 为每个代理复制防护脚本
for agent in "${AGENTS[@]}"; do
    AGENT_DIR="$HOME/openclaw/agents/$agent"
    mkdir -p "$AGENT_DIR/scripts"
    
    # 复制防护脚本
    cp "$SOURCE_DIR/startup_memory_guard.sh" "$AGENT_DIR/scripts/"
    cp "$SOURCE_DIR/safe_memory_search.sh" "$AGENT_DIR/scripts/"
    
    # 设置可执行权限
    chmod +x "$AGENT_DIR/scripts/"*.sh
    
    echo "✅ Deployed memory guard to $agent"
done

echo ""
echo "✅ Memory guard deployment complete for all agents"
echo "⚠️  Remember to manually update each agent's AGENTS.md with the MANDATORY STARTUP CHECK section"