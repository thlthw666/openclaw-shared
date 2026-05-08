#!/usr/bin/env bash
# Skill Graph Fragmenter - 碎片化引擎
# 将超标的 SKILL.md 自动拆分为索引 + 碎片结构
#
# 工作流程：
# 1. 备份原文件
# 2. 按 ## 二级标题拆分为碎片文件
# 3. 为每个碎片生成 YAML frontmatter
# 4. 生成瘦身后的 SKILL.md（索引表 + 精简核心）
#
# 用法: bash fragmenter.sh <skill_name> [skills_dir]

set -euo pipefail

SKILL_NAME="${1:?用法: fragmenter.sh <skill_name> [skills_dir]}"
SKILLS_DIR="${2:-$HOME/.openclaw/skills}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

SKILL_DIR="$SKILLS_DIR/$SKILL_NAME"
SKILL_FILE=""

# 查找 SKILL.md
if [ -f "$SKILL_DIR/SKILL.md" ]; then
    SKILL_FILE="$SKILL_DIR/SKILL.md"
elif found=$(find "$SKILL_DIR" -maxdepth 2 -name "SKILL.md" -type f | head -1) && [ -n "$found" ]; then
    SKILL_FILE="$found"
fi

if [ -z "$SKILL_FILE" ] || [ ! -f "$SKILL_FILE" ]; then
    echo "❌ 找不到 $SKILL_NAME 的 SKILL.md"
    exit 1
fi

SKILL_BASE=$(dirname "$SKILL_FILE")
REFS_DIR="$SKILL_BASE/references"
BACKUP_DIR="$SKILL_BASE/.backup"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

lines=$(wc -l < "$SKILL_FILE")
bytes=$(wc -c < "$SKILL_FILE")

echo "🔧 Skill Graph Fragmenter"
echo "   技能: $SKILL_NAME"
echo "   文件: $SKILL_FILE"
echo "   当前: $lines 行, ${bytes}B"
echo ""

# Step 1: 备份
echo "📦 Step 1: 备份原文件"
mkdir -p "$BACKUP_DIR"
cp "$SKILL_FILE" "$BACKUP_DIR/SKILL.md.$TIMESTAMP"
echo "   备份到: $BACKUP_DIR/SKILL.md.$TIMESTAMP"

# Step 2: 提取 YAML frontmatter
echo "📋 Step 2: 提取 YAML frontmatter"
yaml_end=$(awk '/^---$/{n++; if(n==2){print NR; exit}}' "$SKILL_FILE")
if [ -z "$yaml_end" ]; then
    yaml_end=0
    yaml_block=""
    echo "   ⚠️ 没有 YAML frontmatter"
else
    yaml_block=$(sed -n "1,${yaml_end}p" "$SKILL_FILE")
    echo "   提取了 $yaml_end 行 YAML"
fi

# Step 3: 按 ## 二级标题拆分
echo "📂 Step 3: 按二级标题拆分内容"
mkdir -p "$REFS_DIR"

# 提取 body（跳过 YAML 和第一个 # 标题行）
body_start=$((yaml_end + 1))
body=$(tail -n +$body_start "$SKILL_FILE")

# 用 awk 按 ## 拆分
fragment_count=0
current_file=""
current_title=""
declare -A fragments  # title -> filename

# 先收集所有二级标题及其内容
temp_dir=$(mktemp -d)
trap "rm -rf $temp_dir" EXIT

awk -v outdir="$temp_dir" '
BEGIN { fnum=0; fname="" }
/^## / {
    fnum++
    title = $0
    sub(/^## */, "", title)
    # 简化：只保留字母数字和中文，其余替换
    gsub(/[[:punct:]]/, "", title)
    gsub(/[[:space:]]+/, "-", title)
    fname = outdir "/" sprintf("%02d", fnum) "_" title ".md"
    print "---TITLE:" $0 > fname
}
fname != "" { print >> fname }
END { print fnum > outdir "/_count" }
' <<< "$body"

fragment_count=$(cat "$temp_dir/_count" 2>/dev/null || echo "0")
echo "   发现 $fragment_count 个二级标题段落"

if [ "$fragment_count" -lt 2 ]; then
    echo "   ⚠️ 段落太少（<2），不适合自动拆分"
    echo "   建议手动拆分或调整标题结构"
    exit 0
fi

# Step 4: 生成碎片文件
echo "✂️  Step 4: 生成碎片文件"

index_entries=()

for frag_file in "$temp_dir"/*.md; do
    [ -f "$frag_file" ] || continue
    
    # 提取标题
    title_line=$(head -1 "$frag_file" | sed 's/^---TITLE://')
    clean_title=$(echo "$title_line" | sed 's/^## *//')
    
    # 生成文件名
    filename=$(basename "$frag_file" | sed 's/^[0-9]*_//')
    # 确保文件名合理
    if [ ${#filename} -gt 60 ]; then
        filename=$(echo "$filename" | cut -c1-60).md
    fi
    
    # 内容（去掉第一行的 TITLE 标记）
    content=$(tail -n +2 "$frag_file")
    content_lines=$(echo "$content" | wc -l)
    
    # 生成占位 description（标记为待润色）
    # 注意：自动生成的 description 质量不足以支撑 agent 路由
    # 碎片化完成后需要由 agent 手动润色每个 description
    desc="[待润色] ${clean_title}的详细说明"
    
    # 写入碎片文件
    target="$REFS_DIR/$filename"
    cat > "$target" << FRAGEOF
---
title: "$clean_title"
description: "$desc"
---

$title_line

$content
FRAGEOF
    
    echo "   📄 $filename ($content_lines 行)"
    
    # 收集索引条目
    index_entries+=("| [$clean_title](references/$filename) | $desc |")
done

# Step 5: 生成瘦身后的 SKILL.md
echo "📝 Step 5: 生成索引式 SKILL.md"

# 提取原始 YAML 中的 name 和 description
orig_name=$(echo "$yaml_block" | grep '^name:' | sed 's/^name: *//' | tr -d '"' | head -1)
orig_desc=$(echo "$yaml_block" | sed -n '/^description:/,/^[a-z]/p' | head -1 | sed 's/^description: *//' | tr -d '"')

if [ -z "$orig_name" ]; then
    orig_name="$SKILL_NAME"
fi
if [ -z "$orig_desc" ]; then
    orig_desc="$SKILL_NAME skill"
fi

# 提取第一个 # 标题后到第一个 ## 之间的内容作为概述
overview=$(awk '
/^# / { found=1; next }
/^## / { if(found) exit }
found { print }
' <<< "$body" | head -20)

# 写入新的 SKILL.md
NEW_SKILL=$(mktemp)
{
    # YAML frontmatter（保留原始的完整 YAML）
    echo "$yaml_block"
    echo ""
    
    # 标题
    echo "# $orig_name"
    echo ""
    
    # 概述（精简）
    if [ -n "$overview" ]; then
        echo "$overview" | head -10
        echo ""
    fi
    
    # 索引表
    echo "## 参考文档索引"
    echo ""
    echo "| 文档 | 描述 |"
    echo "|------|------|"
    for entry in "${index_entries[@]}"; do
        echo "$entry"
    done
    echo ""
    echo "需要详细信息时，根据上表按需读取对应的 references/ 文件。"
    
} > "$NEW_SKILL"
cp "$NEW_SKILL" "$SKILL_FILE"
rm -f "$NEW_SKILL"

new_lines=$(wc -l < "$SKILL_FILE")
new_bytes=$(wc -c < "$SKILL_FILE")

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 碎片化完成"
echo "   原始: $lines 行, ${bytes}B"
echo "   现在: $new_lines 行, ${new_bytes}B"
echo "   压缩率: $(( (lines - new_lines) * 100 / lines ))%"
echo "   碎片数: $fragment_count 个文件"
echo "   备份: $BACKUP_DIR/SKILL.md.$TIMESTAMP"
echo ""
echo "⚠️  重要：碎片文件的 description 为占位符，需要手动润色！"
echo "   每个碎片的 description 应该是语义提炼的一句话总结，而非机械截取。"
echo "   好的 description 让 agent 在不打开文件的情况下就能判断是否需要读取。"
echo ""
echo "   润色方法："
echo "   1. 逐个读取 references/ 下的碎片文件"
echo "   2. 理解内容后写一句精炼的 description（80字以内）"
echo "   3. 同时更新 SKILL.md 索引表中的描述列"
echo "   4. 增加'何时读取'列，告诉 agent 在什么场景下加载该碎片"
echo ""
echo "   如需回滚: cp '$BACKUP_DIR/SKILL.md.$TIMESTAMP' '$SKILL_FILE'"
