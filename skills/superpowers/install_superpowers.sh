#!/bin/bash
# Superpowers for OpenClaw - 安装脚本
# 从 GitHub 移植 Jesse Vincent 的 Superpowers 技能框架

SKILLS_DIR="/home/node/.openclaw/workspace/skills/superpowers/skills"
REPO_URL="https://raw.githubusercontent.com/obra/superpowers/main/skills"

# 创建技能目录
mkdir -p "$SKILLS_DIR"

# 所有技能列表
SKILLS=(
    "brainstorming"
    "test-driven-development"
    "writing-plans"
    "subagent-driven-development"
    "requesting-code-review"
    "systematic-debugging"
    "using-git-worktrees"
    "verification-before-completion"
    "finishing-a-development-branch"
    "dispatching-parallel-agents"
    "receiving-code-review"
    "executing-plans"
    "using-superpowers"
    "writing-skills"
)

echo "🚀 开始安装 Superpowers 技能..."

for skill in "${SKILLS[@]}"; do
    echo "📦 下载技能: $skill"
    mkdir -p "$SKILLS_DIR/$skill"
    
    # 下载 SKILL.md
    curl -s "$REPO_URL/$skill/SKILL.md" -o "$SKILLS_DIR/$skill/SKILL.md"
    
    # 检查是否有其他文件需要下载
    # 例如 @testing-anti-patterns.md 等
    if [ "$skill" = "test-driven-development" ]; then
        curl -s "$REPO_URL/$skill/@testing-anti-patterns.md" -o "$SKILLS_DIR/$skill/@testing-anti-patterns.md" 2>/dev/null || true
    fi
    
    if [ -f "$SKILLS_DIR/$skill/SKILL.md" ]; then
        echo "  ✅ $skill 下载成功"
    else
        echo "  ❌ $skill 下载失败"
    fi
done

echo ""
echo "✅ Superpowers 技能安装完成!"
echo "📁 安装位置: $SKILLS_DIR"
echo ""
echo "📚 可用技能:"
ls -la "$SKILLS_DIR"
