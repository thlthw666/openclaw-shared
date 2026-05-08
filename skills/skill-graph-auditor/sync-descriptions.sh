#!/usr/bin/env bash
# sync-descriptions.sh - 从 SKILL.md 索引表同步 description 到碎片文件
# 当 SKILL.md 索引表已手动润色后，用此脚本将 description 写回碎片文件的 YAML
#
# 用法: bash sync-descriptions.sh <skill_name> [skills_dir]

set -euo pipefail

SKILL_NAME="${1:?用法: sync-descriptions.sh <skill_name> [skills_dir]}"
SKILLS_DIR="${2:-$HOME/.openclaw/skills}"

SKILL_DIR="$SKILLS_DIR/$SKILL_NAME"
SKILL_FILE=""

if [ -f "$SKILL_DIR/SKILL.md" ]; then
    SKILL_FILE="$SKILL_DIR/SKILL.md"
elif found=$(find "$SKILL_DIR" -maxdepth 2 -name "SKILL.md" -type f | head -1) && [ -n "$found" ]; then
    SKILL_FILE="$found"
fi

[ -z "$SKILL_FILE" ] && { echo "❌ 找不到 SKILL.md"; exit 1; }

SKILL_BASE=$(dirname "$SKILL_FILE")
REFS_DIR="$SKILL_BASE/references"
[ -d "$REFS_DIR" ] || { echo "❌ 没有 references/"; exit 1; }

echo "🔄 同步 description: $SKILL_NAME"

synced=0

# 从 SKILL.md 索引表提取 filename → description 映射
# 格式: | [标题](references/文件名.md) | 描述 | 何时读取 |
while IFS='|' read -r _ link_col desc_col _; do
    # 提取文件名
    filename=$(echo "$link_col" | grep -oP 'references/[^)]+\.md' | sed 's|references/||' || true)
    [ -z "$filename" ] && continue
    
    # 提取 description（去掉首尾空格）
    desc=$(echo "$desc_col" | sed 's/^ *//;s/ *$//')
    [ -z "$desc" ] && continue
    
    target="$REFS_DIR/$filename"
    [ -f "$target" ] || continue
    
    # 转义 description 中的特殊字符
    desc_escaped=$(echo "$desc" | sed 's/[&/\]/\\&/g')
    
    # 更新碎片文件的 YAML description
    if head -1 "$target" | grep -q '^---'; then
        if grep -q '^description:' "$target"; then
            sed -i "s|^description: .*|description: \"$desc_escaped\"|" "$target"
        else
            # 在第二个 --- 之前插入 description
            sed -i "/^---$/a description: \"$desc_escaped\"" "$target"
        fi
    else
        # 没有 YAML，添加
        title=$(echo "$filename" | sed 's/\.md$//')
        tmp=$(mktemp)
        {
            echo "---"
            echo "title: \"$title\""
            echo "description: \"$desc_escaped\""
            echo "---"
            echo ""
            cat "$target"
        } > "$tmp"
        mv "$tmp" "$target"
    fi
    
    synced=$((synced + 1))
    echo "  ✅ $filename"
done < <(grep '| \[' "$SKILL_FILE")

echo ""
echo "✅ 同步完成: $synced 个碎片"
