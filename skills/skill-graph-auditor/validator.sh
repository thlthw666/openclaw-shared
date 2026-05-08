#!/usr/bin/env bash
# Skill Graph Validator - 改造后验证器
# 检查碎片化改造的完整性和质量

set -euo pipefail

SKILLS_DIR="${1:-$HOME/.openclaw/skills}"
errors=0
warnings=0
checked=0

echo "🔍 Skill Graph Validator - 改造质量检查"
echo "   扫描目录: $SKILLS_DIR"
echo ""

for skill_dir in "$SKILLS_DIR"/*/; do
    [ -d "$skill_dir" ] || continue
    skill_name=$(basename "$skill_dir")
    
    # 查找 SKILL.md
    skill_file=""
    if [ -f "$skill_dir/SKILL.md" ]; then
        skill_file="$skill_dir/SKILL.md"
    else
        found=$(find "$skill_dir" -maxdepth 2 -name "SKILL.md" -type f | head -1)
        [ -n "$found" ] && skill_file="$found"
    fi
    [ -z "$skill_file" ] && continue
    
    skill_base=$(dirname "$skill_file")
    refs_dir="$skill_base/references"
    
    # 只检查有 references/ 的技能
    [ -d "$refs_dir" ] || continue
    
    checked=$((checked + 1))
    issues=()
    
    ref_count=$(find "$refs_dir" -name "*.md" -type f | wc -l)
    
    # 检查 1: SKILL.md 是否引用了 references/
    if ! grep -q 'references/' "$skill_file" 2>/dev/null; then
        issues+=("❌ SKILL.md 没有引用 references/ 目录")
        errors=$((errors + 1))
    fi
    
    # 检查 2: 每个碎片文件是否有 YAML frontmatter
    while IFS= read -r ref_file; do
        ref_name=$(basename "$ref_file")
        if ! head -1 "$ref_file" 2>/dev/null | grep -q '^---'; then
            issues+=("⚠️ $ref_name 缺少 YAML frontmatter")
            warnings=$((warnings + 1))
        else
            # 检查是否有 description
            yaml_section=$(sed -n '/^---$/,/^---$/p' "$ref_file")
            if ! echo "$yaml_section" | grep -q 'description:'; then
                issues+=("⚠️ $ref_name 有 YAML 但缺少 description")
                warnings=$((warnings + 1))
            fi
        fi
    done < <(find "$refs_dir" -name "*.md" -type f)
    
    # 检查 3: SKILL.md 中引用的文件是否都存在
    while IFS= read -r ref_path; do
        full_path="$skill_base/$ref_path"
        if [ ! -f "$full_path" ]; then
            issues+=("❌ 引用的文件不存在: $ref_path")
            errors=$((errors + 1))
        fi
    done < <(grep -oP 'references/[^\s\)"|]+\.md' "$skill_file" 2>/dev/null | sort -u)
    
    # 检查 4: references/ 中的文件是否都被 SKILL.md 引用
    while IFS= read -r ref_file; do
        ref_name=$(basename "$ref_file")
        if ! grep -q "$ref_name" "$skill_file" 2>/dev/null; then
            issues+=("⚠️ $ref_name 存在但未被 SKILL.md 引用（孤立碎片）")
            warnings=$((warnings + 1))
        fi
    done < <(find "$refs_dir" -name "*.md" -type f)
    
    # 检查 5: SKILL.md 瘦身程度
    skill_lines=$(wc -l < "$skill_file")
    total_ref_lines=0
    while IFS= read -r ref_file; do
        ref_lines=$(wc -l < "$ref_file")
        total_ref_lines=$((total_ref_lines + ref_lines))
    done < <(find "$refs_dir" -name "*.md" -type f)
    
    if [ "$total_ref_lines" -gt 0 ]; then
        ratio=$((skill_lines * 100 / (skill_lines + total_ref_lines)))
        if [ "$ratio" -gt 50 ]; then
            issues+=("⚠️ SKILL.md 占比 ${ratio}%，碎片化不充分（目标 <30%）")
            warnings=$((warnings + 1))
        fi
    fi
    
    # 输出
    if [ ${#issues[@]} -eq 0 ]; then
        echo "✅ $skill_name ($ref_count 碎片, SKILL.md ${skill_lines}行)"
    else
        echo "📋 $skill_name ($ref_count 碎片, SKILL.md ${skill_lines}行)"
        for issue in "${issues[@]}"; do
            echo "   └─ $issue"
        done
    fi
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 验证总结"
echo "   检查: $checked 个有碎片结构的技能"
echo "   错误: $errors"
echo "   警告: $warnings"

if [ "$errors" -eq 0 ] && [ "$warnings" -eq 0 ]; then
    echo "   🎉 全部通过！"
elif [ "$errors" -eq 0 ]; then
    echo "   ⚠️ 有警告但无严重错误"
else
    echo "   ❌ 有错误需要修复"
    exit 1
fi
