#!/bin/bash
# 检测代码中的敏感信息（API keys, tokens, passwords）
# 使用方法: ./detect_secrets.sh [directory]

DIR="${1:-.}"

echo "Scanning for potential secrets in: $DIR"
echo "================================================"

# 搜索常见敏感信息模式
grep -r -n -i \
    -e "api_key" \
    -e "API_KEY" \
    -e "apikey" \
    -e "password" \
    -e "PASSWORD" \
    -e "token" \
    -e "TOKEN" \
    -e "secret" \
    -e "SECRET" \
    -e "sk-[a-zA-Z0-9]\{20,\}" \
    -e "ghp_[a-zA-Z0-9]\{36\}" \
    -e "github_pat_[a-zA-Z0-9_]\{82\}" \
    "$DIR" \
    --include="*.json" \
    --include="*.md" \
    --include="*.txt" \
    --include="*.yaml" \
    --include="*.yml" \
    --include="*.env" \
    --include="*.config" \
    --exclude-dir=".git" \
    --exclude-dir="node_modules" \
    --exclude-dir="venv" \
    2>/dev/null || echo "No potential secrets found."

echo ""
echo "================================================"
echo "⚠️  Review the results above carefully."
echo "If secrets are found, add them to .gitignore before pushing."
