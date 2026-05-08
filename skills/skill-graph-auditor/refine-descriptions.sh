#!/usr/bin/env bash
# refine-descriptions.sh - 碎片 description 语义润色脚本
# 读取每个碎片文件，提取语义摘要替换机械截取的 description
# 同时重建 SKILL.md 索引表，增加"何时读取"列
#
# 用法: bash refine-descriptions.sh <skill_name> [skills_dir]

set -euo pipefail

SKILL_NAME="${1:?用法: refine-descriptions.sh <skill_name> [skills_dir]}"
SKILLS_DIR="${2:-$HOME/.openclaw/skills}"

SKILL_DIR="$SKILLS_DIR/$SKILL_NAME"
SKILL_FILE=""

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

if [ ! -d "$REFS_DIR" ]; then
    echo "❌ $SKILL_NAME 没有 references/ 目录"
    exit 1
fi

echo "🔧 Description 语义润色: $SKILL_NAME"
echo ""

# 提取语义 description 的函数
# 策略：
# 1. 跳过 YAML frontmatter 和标题行
# 2. 跳过代码块、表格、列表符号、空行
# 3. 找到第一段有意义的散文文本
# 4. 如果没有散文，从列表项中提取关键词组合
# 5. 限制 80 字符，确保是完整的语义单元
extract_semantic_desc() {
    local file="$1"
    local title="$2"
    
    # 跳过 YAML，提取 body
    local body
    body=$(awk '
        BEGIN { in_yaml=0; yaml_count=0; in_code=0 }
        /^---$/ { yaml_count++; if(yaml_count<=2) { in_yaml=1; next } }
        yaml_count==2 && in_yaml { in_yaml=0; next }
        in_yaml { next }
        /^```/ { in_code=!in_code; next }
        in_code { next }
        /^##? / { next }
        { print }
    ' "$file")
    
    # 策略1: 找第一段散文（非列表、非表格、非空行、>20字符的行）
    local prose
    prose=$(echo "$body" | grep -v '^$' | grep -v '^[|*\->#`]' | grep -v '^\*\*' | grep -v '^[0-9]\.' | head -3 | tr '\n' ' ' | sed 's/  */ /g' | sed 's/^ *//;s/ *$//')
    
    if [ ${#prose} -gt 20 ]; then
        # 截取到第一个句号或逗号后的完整语义单元
        local trimmed
        trimmed=$(echo "$prose" | cut -c1-120)
        # 尝试在句号、问号、感叹号处截断
        local at_sentence
        at_sentence=$(echo "$trimmed" | grep -oP '^.+?[。.!！?？]' | head -1)
        if [ -n "$at_sentence" ] && [ ${#at_sentence} -gt 20 ]; then
            echo "$at_sentence"
            return
        fi
        # 否则在逗号处截断
        local at_comma
        at_comma=$(echo "$trimmed" | grep -oP '^.+?[，,]' | head -1)
        if [ -n "$at_comma" ] && [ ${#at_comma} -gt 20 ]; then
            echo "$at_comma"
            return
        fi
        echo "$trimmed"
        return
    fi
    
    # 策略2: 从列表项提取关键内容
    local list_items
    list_items=$(echo "$body" | grep -E '^[-*] ' | sed 's/^[-*] //' | head -5 | tr '\n' '、' | sed 's/、$//')
    
    if [ ${#list_items} -gt 10 ]; then
        echo "涵盖：$(echo "$list_items" | cut -c1-100)"
        return
    fi
    
    # 策略3: 从加粗文本提取
    local bold_text
    bold_text=$(echo "$body" | grep -oP '\*\*[^*]+\*\*' | head -3 | sed 's/\*\*//g' | tr '\n' '、' | sed 's/、$//')
    
    if [ ${#bold_text} -gt 10 ]; then
        echo "$bold_text"
        return
    fi
    
    # 兜底：用标题
    echo "${title}的详细说明"
}

# 推断"何时读取"的函数
infer_when_to_read() {
    local file="$1"
    local title_lower
    title_lower=$(echo "$2" | tr '[:upper:]' '[:lower:]')
    
    # 基于标题关键词推断
    case "$title_lower" in
        *概述*|*overview*|*introduction*|*简介*)
            echo "初次了解该技能时" ;;
        *快速开始*|*quickstart*|*getting*started*|*安装*|*installation*)
            echo "需要部署或开始使用时" ;;
        *配置*|*config*|*设置*|*setup*)
            echo "需要修改配置时" ;;
        *故障*|*troubleshoot*|*问题*|*faq*|*常见问题*)
            echo "遇到错误或问题时" ;;
        *架构*|*architecture*|*设计*|*原理*)
            echo "需要理解系统设计时" ;;
        *示例*|*example*|*案例*|*实战*)
            echo "需要参考实际用法时" ;;
        *api*|*接口*|*调用*|*高级用法*)
            echo "需要编程集成时" ;;
        *风险*|*限制*|*局限*|*安全*|*security*)
            echo "评估风险或安全性时" ;;
        *数据*|*data*|*source*)
            echo "配置数据源时" ;;
        *优势*|*advantage*|*特性*|*feature*)
            echo "评估是否采用时" ;;
        *复盘*|*review*|*运维*|*ops*)
            echo "排查历史问题时" ;;
        *流程*|*workflow*|*pipeline*|*处理*)
            echo "执行具体操作流程时" ;;
        *规则*|*rule*|*约束*|*constraint*|*核心*)
            echo "需要遵循规范时" ;;
        *模板*|*template*)
            echo "创建新内容时" ;;
        *)
            echo "需要该主题详细信息时" ;;
    esac
}

# 处理每个碎片文件
index_entries=()
refined_count=0

for ref_file in "$REFS_DIR"/*.md; do
    [ -f "$ref_file" ] || continue
    
    filename=$(basename "$ref_file")
    
    # 提取当前 title
    current_title=$(sed -n '/^title:/s/^title: *"*//;s/"*$//p' "$ref_file" | head -1)
    if [ -z "$current_title" ]; then
        current_title=$(echo "$filename" | sed 's/\.md$//')
    fi
    
    # 生成语义 description
    new_desc=$(extract_semantic_desc "$ref_file" "$current_title")
    # 清理引号
    new_desc=$(echo "$new_desc" | sed 's/"/\\"/g')
    
    # 推断何时读取
    when_to_read=$(infer_when_to_read "$ref_file" "$current_title")
    
    # 更新碎片文件的 YAML
    if head -1 "$ref_file" | grep -q '^---'; then
        # 替换 description 行
        sed -i "s|^description: .*|description: \"$new_desc\"|" "$ref_file"
    else
        # 添加 YAML frontmatter
        tmp=$(mktemp)
        {
            echo "---"
            echo "title: \"$current_title\""
            echo "description: \"$new_desc\""
            echo "---"
            echo ""
            cat "$ref_file"
        } > "$tmp"
        mv "$tmp" "$ref_file"
    fi
    
    refined_count=$((refined_count + 1))
    
    # 收集索引条目（三列：文档、描述、何时读取）
    index_entries+=("| [$current_title](references/$filename) | $new_desc | $when_to_read |")
    
    echo "  ✅ $filename"
    echo "     desc: $new_desc"
    echo "     when: $when_to_read"
done

# 重建 SKILL.md 索引表
echo ""
echo "📝 重建 SKILL.md 索引表（三列）"

# 提取 SKILL.md 的 YAML 和概述部分
yaml_block=$(sed -n '1,/^---$/p' "$SKILL_FILE" | head -$(awk '/^---$/{n++; if(n==2){print NR; exit}}' "$SKILL_FILE"))
orig_name=$(echo "$yaml_block" | grep '^name:' | sed 's/^name: *//' | tr -d '"' | head -1)
orig_desc_line=$(echo "$yaml_block" | grep '^description:' | head -1)

# 提取概述（YAML 和索引表之间的内容）
overview=$(awk '
    BEGIN { in_yaml=0; yaml_count=0; found_index=0 }
    /^---$/ { yaml_count++; next }
    yaml_count < 2 { next }
    /^## 参考文档索引/ { found_index=1; exit }
    { print }
' "$SKILL_FILE")

# 写入新的 SKILL.md
NEW_SKILL=$(mktemp)
{
    echo "$yaml_block"
    echo ""
    
    if [ -n "$overview" ]; then
        echo "$overview"
    else
        echo "# $orig_name"
        echo ""
    fi
    
    echo "## 参考文档索引"
    echo ""
    echo "| 文档 | 描述 | 何时读取 |"
    echo "|------|------|----------|"
    for entry in "${index_entries[@]}"; do
        echo "$entry"
    done
    echo ""
    echo "需要详细信息时，根据上表按需读取对应的 references/ 文件。"
    
} > "$NEW_SKILL"
cp "$NEW_SKILL" "$SKILL_FILE"
rm -f "$NEW_SKILL"

new_lines=$(wc -l < "$SKILL_FILE")

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 润色完成"
echo "   润色碎片: $refined_count 个"
echo "   SKILL.md: $new_lines 行（含三列索引表）"
