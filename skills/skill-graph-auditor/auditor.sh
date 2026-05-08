#!/usr/bin/env bash
# Skill Graph Auditor - 体检扫描器
# 扫描所有 SKILL.md，检测体积超标、缺少 YAML、索引缺失等问题
# 输出 JSON 报告 + 人类可读摘要

set -euo pipefail

SKILLS_DIR="${1:-$HOME/.openclaw/skills}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPORT_DIR="$SCRIPT_DIR/reports"
TIMESTAMP=$(date +%Y-%m-%d_%H%M%S)
REPORT_FILE="$REPORT_DIR/audit-$TIMESTAMP.json"
SUMMARY_FILE="$REPORT_DIR/audit-$TIMESTAMP.summary.md"

# 阈值
WARN_LINES=200
CRIT_LINES=400
WARN_BYTES=8192
CRIT_BYTES=16384

mkdir -p "$REPORT_DIR"

# 颜色
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

echo "🔍 Skill Graph Auditor - 开始体检"
echo "   扫描目录: $SKILLS_DIR"
echo "   时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# JSON 数组开始
echo '[' > "$REPORT_FILE"
first=true

# 摘要计数
total=0
healthy=0
warning=0
critical=0
no_yaml=0
needs_fragment=0

# 去重：同一个真实目录（realpath）只扫描一次，避免 symlink 别名重复计入
# shellcheck disable=SC2034
declare -A seen_realpaths=()
skipped_alias=0

# 摘要 markdown
cat > "$SUMMARY_FILE" << 'EOF'
# Skill 体检报告

EOF
echo "扫描时间: $(date '+%Y-%m-%d %H:%M:%S')" >> "$SUMMARY_FILE"
echo "" >> "$SUMMARY_FILE"

for skill_dir in "$SKILLS_DIR"/*/; do
    [ -d "$skill_dir" ] || continue

    # realpath 去重：同一目录的软链接别名只保留首次扫描项
    real_dir=$(realpath -e "$skill_dir" 2>/dev/null || true)
    [ -z "$real_dir" ] && continue
    if [ -n "${seen_realpaths[$real_dir]+x}" ]; then
        skipped_alias=$((skipped_alias + 1))
        continue
    fi
    seen_realpaths[$real_dir]=1

    # 后续统一用真实目录，避免软链接别名进入报告
    skill_dir="$real_dir"
    skill_name=$(basename "$real_dir")
    
    # 查找 SKILL.md（可能在子目录）
    skill_file=""
    if [ -f "$skill_dir/SKILL.md" ]; then
        skill_file="$skill_dir/SKILL.md"
    else
        # 搜索子目录
        found=$(find "$skill_dir" -maxdepth 2 -name "SKILL.md" -type f | head -1)
        if [ -n "$found" ]; then
            skill_file="$found"
        fi
    fi
    
    [ -z "$skill_file" ] && continue
    
    total=$((total + 1))
    
    # 基本指标
    lines=$(wc -l < "$skill_file")
    bytes=$(wc -c < "$skill_file")
    
    # 检查 YAML frontmatter
    has_yaml=false
    has_description=false
    if head -1 "$skill_file" | grep -q '^---'; then
        has_yaml=true
        if sed -n '/^---$/,/^---$/p' "$skill_file" | grep -q 'description:'; then
            has_description=true
        fi
    fi
    
    # 检查 references 目录
    has_refs=false
    ref_count=0
    refs_dir=""
    if [ -d "$skill_dir/references" ]; then
        has_refs=true
        refs_dir="$skill_dir/references"
    elif [ -d "$(dirname "$skill_file")/references" ]; then
        has_refs=true
        refs_dir="$(dirname "$skill_file")/references"
    fi
    
    if [ -n "$refs_dir" ]; then
        ref_count=$(find "$refs_dir" -name "*.md" -type f | wc -l)
    fi
    
    # 检查碎片文件的 YAML
    refs_with_yaml=0
    refs_without_yaml=0
    if [ -n "$refs_dir" ] && [ "$ref_count" -gt 0 ]; then
        while IFS= read -r ref_file; do
            if head -1 "$ref_file" 2>/dev/null | grep -q '^---'; then
                refs_with_yaml=$((refs_with_yaml + 1))
            else
                refs_without_yaml=$((refs_without_yaml + 1))
            fi
        done < <(find "$refs_dir" -name "*.md" -type f)
    fi
    
    # 检查 SKILL.md 中是否有索引表（引用 references/）
    has_index_table=false
    if grep -q 'references/' "$skill_file" 2>/dev/null; then
        has_index_table=true
    fi
    
    # 判定等级
    level="healthy"
    issues=()
    suggestions=()
    
    if [ "$lines" -gt "$CRIT_LINES" ]; then
        level="critical"
        issues+=("SKILL.md 行数 $lines 超过阈值 $CRIT_LINES")
        suggestions+=("需要碎片化拆分：将详细内容移到 references/ 目录")
        needs_fragment=$((needs_fragment + 1))
    elif [ "$lines" -gt "$WARN_LINES" ]; then
        if [ "$level" != "critical" ]; then level="warning"; fi
        issues+=("SKILL.md 行数 $lines 超过警告阈值 $WARN_LINES")
        suggestions+=("建议碎片化：将示例和详细说明移到 references/")
    fi
    
    if [ "$bytes" -gt "$CRIT_BYTES" ]; then
        level="critical"
        issues+=("SKILL.md 体积 ${bytes}B 超过阈值 ${CRIT_BYTES}B")
    elif [ "$bytes" -gt "$WARN_BYTES" ]; then
        if [ "$level" != "critical" ]; then level="warning"; fi
        issues+=("SKILL.md 体积 ${bytes}B 超过警告阈值 ${WARN_BYTES}B")
    fi
    
    if [ "$has_description" = false ]; then
        if [ "$level" = "healthy" ]; then level="warning"; fi
        issues+=("缺少 YAML description 字段")
        suggestions+=("添加 YAML frontmatter 的 description 字段")
        no_yaml=$((no_yaml + 1))
    fi
    
    if [ "$lines" -gt "$WARN_LINES" ] && [ "$has_refs" = false ]; then
        issues+=("大文件但没有 references/ 目录")
        suggestions+=("创建 references/ 目录并拆分内容")
    fi
    
    if [ "$has_refs" = true ] && [ "$refs_without_yaml" -gt 0 ]; then
        issues+=("$refs_without_yaml 个碎片文件缺少 YAML frontmatter")
        suggestions+=("为碎片文件添加 YAML description，提升 agent 路由精度")
    fi
    
    # 检查碎片 description 质量
    if [ -n "$refs_dir" ] && [ "$ref_count" -gt 0 ]; then
        bad_desc=0
        while IFS= read -r ref_file; do
            # 正确提取 YAML frontmatter 中的 description
            ref_desc=$(awk '
                BEGIN { in_yaml=0; yaml_count=0 }
                /^---$/ { yaml_count++; next }
                yaml_count==1 && /^description:/ {
                    sub(/^description: *"?/, "")
                    sub(/"? *$/, "")
                    print
                    exit
                }
                yaml_count>=2 { exit }
            ' "$ref_file" 2>/dev/null)
            
            if [ -z "$ref_desc" ] || echo "$ref_desc" | grep -qE '^\[待润色\]|^```|^涵盖：[❌✅]|的详细说明$|^---$'; then
                bad_desc=$((bad_desc + 1))
            fi
        done < <(find "$refs_dir" -name "*.md" -type f)
        if [ "$bad_desc" -gt 0 ]; then
            if [ "$level" = "healthy" ]; then level="warning"; fi
            issues+=("$bad_desc 个碎片的 description 质量不达标（占位符或机械截取）")
            suggestions+=("用 agent 润色碎片 description，确保是语义提炼的一句话总结")
        fi
    fi
    
    if [ "$lines" -gt "$WARN_LINES" ] && [ "$has_refs" = true ] && [ "$has_index_table" = false ]; then
        issues+=("有 references/ 但 SKILL.md 中没有索引表")
        suggestions+=("在 SKILL.md 中添加参考文档索引表")
    fi
    
    # 计数
    case "$level" in
        healthy)  healthy=$((healthy + 1)) ;;
        warning)  warning=$((warning + 1)) ;;
        critical) critical=$((critical + 1)) ;;
    esac
    
    # 输出到终端
    case "$level" in
        healthy)  icon="✅"; color="$GREEN" ;;
        warning)  icon="⚠️"; color="$YELLOW" ;;
        critical) icon="🔴"; color="$RED" ;;
    esac
    
    printf "${color}${icon} %-30s %4d lines  %6dB  %s${NC}\n" \
        "$skill_name" "$lines" "$bytes" "$level"
    
    for issue in "${issues[@]+"${issues[@]}"}"; do
        echo "   └─ $issue"
    done
    
    # 输出 JSON
    issues_json="[]"
    if [ ${#issues[@]} -gt 0 ]; then
        issues_json=$(printf '%s\n' "${issues[@]}" | jq -R . | jq -s .)
    fi
    suggestions_json="[]"
    if [ ${#suggestions[@]} -gt 0 ]; then
        suggestions_json=$(printf '%s\n' "${suggestions[@]}" | jq -R . | jq -s .)
    fi
    
    if [ "$first" = true ]; then
        first=false
    else
        echo ',' >> "$REPORT_FILE"
    fi
    
    cat >> "$REPORT_FILE" << JSONEOF
  {
    "skill": "$skill_name",
    "level": "$level",
    "lines": $lines,
    "bytes": $bytes,
    "hasYaml": $has_yaml,
    "hasDescription": $has_description,
    "hasRefs": $has_refs,
    "refCount": $ref_count,
    "refsWithYaml": $refs_with_yaml,
    "refsWithoutYaml": $refs_without_yaml,
    "hasIndexTable": $has_index_table,
    "issues": $issues_json,
    "suggestions": $suggestions_json
  }
JSONEOF

    # 写入摘要（只写有问题的）
    if [ "$level" != "healthy" ]; then
        echo "### $icon $skill_name ($level)" >> "$SUMMARY_FILE"
        echo "- 行数: $lines | 体积: ${bytes}B" >> "$SUMMARY_FILE"
        echo "- YAML description: $has_description | references/: $has_refs ($ref_count 文件)" >> "$SUMMARY_FILE"
        for issue in "${issues[@]+"${issues[@]}"}"; do
            echo "- ❗ $issue" >> "$SUMMARY_FILE"
        done
        for sug in "${suggestions[@]+"${suggestions[@]}"}"; do
            echo "- 💡 $sug" >> "$SUMMARY_FILE"
        done
        echo "" >> "$SUMMARY_FILE"
    fi

done

echo ']' >> "$REPORT_FILE"

# 总结
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 体检总结"
echo "   扫描: $total 个技能"
printf "   ${GREEN}✅ 健康: $healthy${NC}\n"
printf "   ${YELLOW}⚠️  警告: $warning${NC}\n"
printf "   ${RED}🔴 超标: $critical${NC}\n"
echo "   缺少 YAML description: $no_yaml"
echo "   需要碎片化: $needs_fragment"
echo "   跳过别名(软链接去重): $skipped_alias"
echo ""
echo "📄 报告: $REPORT_FILE"
echo "📝 摘要: $SUMMARY_FILE"

# 写入摘要尾部
cat >> "$SUMMARY_FILE" << EOF

## 总结

| 指标 | 数量 |
|------|------|
| 扫描技能数 | $total |
| ✅ 健康 | $healthy |
| ⚠️ 警告 | $warning |
| 🔴 超标 | $critical |
| 缺少 YAML description | $no_yaml |
| 需要碎片化 | $needs_fragment |
| 软链接去重跳过数 | $skipped_alias |
EOF

# 如果有超标的，输出改造建议
if [ "$critical" -gt 0 ]; then
    echo ""
    echo "🔧 改造建议："
    echo "   运行碎片化引擎处理超标技能："
    jq -r '.[] | select(.level == "critical") | "   bash skills/skill-graph-auditor/fragmenter.sh " + .skill' "$REPORT_FILE"
fi
