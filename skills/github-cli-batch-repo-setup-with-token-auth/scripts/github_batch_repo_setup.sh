#!/bin/bash
# GitHub CLI 批量仓库创建与推送脚本
# 使用方法: ./github_batch_repo_setup.sh <github_username> <github_token>

set -e

if [ $# -ne 2 ]; then
    echo "Usage: $0 <github_username> <github_token>"
    exit 1
fi

GITHUB_USERNAME="$1"
GITHUB_TOKEN="$2"

# 1. 登录 GitHub CLI
echo "Logging in to GitHub CLI..."
echo "$GITHUB_TOKEN" | gh auth login --with-token

# 2. 验证登录状态
gh auth status

# 3. Token 持久化到系统环境变量
echo "Persisting token to /etc/environment..."
echo "GITHUB_TOKEN=\"$GITHUB_TOKEN\"" | sudo tee -a /etc/environment

# 4. 定义需要创建的仓库列表
REPOS=(
    "workspace-general-agent"
    "workspace-stock-analyst-agent"
    "workspace-writer-agent"
    "workspace-cognitive-agent"
    "workspace-tech-explorer-agent"
)

# 5. 并行创建 GitHub 仓库
echo "Creating GitHub repositories in parallel..."
for repo in "${REPOS[@]}"; do
    gh repo create "$repo" --public &
done
wait

echo "All repositories created successfully!"

# 6. 为每个工作区初始化 git 并推送
BASE_DIR="/home/ubuntu/openclaw/workspaces"

for repo in "${REPOS[@]}"; do
    WORKSPACE_DIR="$BASE_DIR/$repo"
    
    if [ ! -d "$WORKSPACE_DIR" ]; then
        echo "Warning: $WORKSPACE_DIR does not exist, skipping..."
        continue
    fi
    
    echo "Processing $repo..."
    cd "$WORKSPACE_DIR"
    
    # 检查是否已初始化 git
    if [ ! -d ".git" ]; then
        git init
    fi
    
    # 添加 .gitignore 排除敏感信息
    cat > .gitignore << 'EOF'
# 排除可能包含敏感信息的目录
memory/
.dreams/
data-capsules/
*.env
credentials.json
EOF
    
    # 提交代码
    git add .
    git commit -m "Initial commit: workspace setup" || echo "Nothing to commit"
    
    # 添加 remote
    git remote add origin "https://github.com/$GITHUB_USERNAME/$repo.git" 2>/dev/null || \
        git remote set-url origin "https://github.com/$GITHUB_USERNAME/$repo.git"
    
    # 推送到 GitHub
    git push -u origin master || git push -u origin main
    
    echo "$repo pushed successfully!"
done

echo "All workspaces have been set up with version control!"
