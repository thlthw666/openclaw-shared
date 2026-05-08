#!/bin/bash
# 为所有代理部署记忆防护机制

set -e

AGENTS=("trend" "stock-analyst" "writer" "cognitive" "tech-explorer")

echo "Deploying memory guard to all agents..."

for agent in "${AGENTS[@]}"; do
    echo "Processing agent: $agent"
    
    # 创建 scripts 目录
    mkdir -p ~/.kimi/agents/$agent/scripts
    
    # 复制防护脚本
    cp ~/kimi-free-api/scripts/startup_memory_guard.sh ~/.kimi/agents/$agent/scripts/
    cp ~/kimi-free-api/scripts/safe_memory_search.sh ~/.kimi/agents/$agent/scripts/
    
    # 设置可执行权限
    chmod +x ~/.kimi/agents/$agent/scripts/*.sh
    
    echo "✓ $agent deployment complete"
done

echo ""
echo "✅ All agents deployed successfully"
echo "Next: Update each agent's AGENTS.md to add startup checks"
echo "Then: Restart OpenClaw Gateway with 'openclaw doctor --restart'"