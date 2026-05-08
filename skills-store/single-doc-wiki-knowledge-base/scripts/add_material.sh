#!/bin/bash
# Add new material to single-doc-wiki knowledge base
# Usage: ./add_material.sh "content" "keywords" "section_id"

set -e

BASE_DIR="$HOME/.openclaw/single-doc-wiki"
cd "$BASE_DIR"

if [ $# -lt 3 ]; then
  echo "Usage: $0 <content> <keywords> <section_id>"
  echo "Example: $0 'AI发展趋势' 'AI,大模型,多模态' '1.1.1'"
  exit 1
fi

CONTENT="$1"
KEYWORDS="$2"
SECTION_ID="$3"

# Generate filename
DATE=$(date +%Y-%m-%d)
FIRST_KEYWORD=$(echo "$KEYWORDS" | cut -d',' -f1)
FILENAME="${DATE}-${FIRST_KEYWORD}.md"

# Check for filename conflicts and add sequence number if needed
COUNTER=1
BASE_FILENAME="$FILENAME"
while [ -f "materials/$FILENAME" ]; do
  COUNTER=$((COUNTER + 1))
  FILENAME="${DATE}-${FIRST_KEYWORD}-$(printf '%02d' $COUNTER).md"
done

MATERIAL_PATH="materials/$FILENAME"

echo "Creating material file: $MATERIAL_PATH"

# Create material file with frontmatter
cat > "$MATERIAL_PATH" << EOF
---
title: "$FIRST_KEYWORD"
date: $DATE
keywords: [$(echo "$KEYWORDS" | sed 's/,/, /g')]
linked_section: "$SECTION_ID"
---

# $FIRST_KEYWORD

$CONTENT

---

**引用位置**：[MASTER.md § $SECTION_ID](../MASTER.md#section-$SECTION_ID)
EOF

echo "Material file created"

# Update MASTER.md (simplified - in practice would need more sophisticated parsing)
echo "Updating MASTER.md..."
echo "⚠️  Manual step required: Add the following line to section $SECTION_ID in MASTER.md:"
echo "- $CONTENT [[→ 素材]($MATERIAL_PATH)]"

# Update index table (simplified)
echo "Updating index..."
echo "| $DATE | $FIRST_KEYWORD | $SECTION_ID | [链接]($MATERIAL_PATH) |" >> .state/index_updates.txt
echo "⚠️  Manual step required: Add the above line to the 素材索引 table in MASTER.md"

# Git commit
echo "Committing changes..."
git add "$MATERIAL_PATH"
git commit -m "新增: [$FIRST_KEYWORD] (分类: $SECTION_ID)" || echo "Nothing to commit"

echo ""
echo "✅ Material added successfully"
echo "File: $MATERIAL_PATH"
echo "Section: $SECTION_ID"
echo ""
echo "⚠️  Remember to manually update MASTER.md with the new entry and index"
