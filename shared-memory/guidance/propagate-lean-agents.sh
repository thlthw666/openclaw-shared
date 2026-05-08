#!/bin/bash
# propagate-lean-agents.sh
# 将瘦版 AGENTS.md 传播到所有 6 个代理工作区
# 先备份，再替换

set -euo pipefail

TEMPLATE="/root/.openclaw/shared-memory/guidance/AGENTS-TEMPLATE.md"
AGENTS=(
  general-agent
  writer-agent
  stock-analyst-agent
  cognitive-agent
  trend-agent
  tech-explorer-agent
)

TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo "=== Signal-Driven AGENTS.md Propagation ==="
echo "Template: $TEMPLATE ($(wc -l < "$TEMPLATE") lines)"
echo ""

for agent in "${AGENTS[@]}"; do
  ws="/root/.openclaw/workspace-${agent}"
  target="${ws}/AGENTS.md"

  if [ ! -d "$ws" ]; then
    echo "⚠️  $agent: workspace not found, skipping"
    continue
  fi

  if [ ! -f "$target" ]; then
    echo "⚠️  $agent: AGENTS.md not found, skipping"
    continue
  fi

  # Backup
  backup="${ws}/AGENTS.md.bak.${TIMESTAMP}"
  cp "$target" "$backup"
  old_lines=$(wc -l < "$backup")

  # Replace
  cp "$TEMPLATE" "$target"
  new_lines=$(wc -l < "$target")

  echo "✅ $agent: ${old_lines}L → ${new_lines}L (backup: AGENTS.md.bak.${TIMESTAMP})"
done

echo ""
echo "=== Done. All agents updated. ==="
echo "Guidance modules at: /root/.openclaw/shared-memory/guidance/"
echo "To rollback: cp AGENTS.md.bak.${TIMESTAMP} AGENTS.md"
