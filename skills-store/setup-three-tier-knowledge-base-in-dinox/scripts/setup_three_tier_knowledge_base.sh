#!/bin/bash
# Setup three-tier knowledge base structure in Dinox Wiki
# Usage: ./setup_three_tier_knowledge_base.sh

set -e

echo "📚 Setting up three-tier knowledge base in Dinox..."

# Step 1: Check existing boxes
echo "\n1️⃣ Checking existing boxes..."
dino box list

# Step 2: Create Material Layer Box
echo "\n2️⃣ Creating Material Layer Box..."
MATERIAL_BOX_ID=$(dino box create "素材层-原始素材" --description "存放未经处理的原始素材,如文章、文档、网页等" | grep -oP 'id: \K[a-f0-9-]+')
echo "Material Layer Box created: $MATERIAL_BOX_ID"

# Step 3: Create Rule Layer Box
echo "\n3️⃣ Creating Rule Layer Box..."
RULE_BOX_ID=$(dino box create "规则层-Schema规则" --description "存放 Schema 模板和 Prompt 模板,指导知识处理流程" | grep -oP 'id: \K[a-f0-9-]+')
echo "Rule Layer Box created: $RULE_BOX_ID"

# Step 4: Upload Schema templates to Rule Layer
echo "\n4️⃣ Uploading Schema templates to Rule Layer..."
for schema in schema-article.md schema-note.md schema-concept.md schema-skill.md schema-query.md; do
  if [ -f "schema/$schema" ]; then
    echo "Uploading $schema..."
    dino wiki ingest "$RULE_BOX_ID" --file "schema/$schema"
  else
    echo "⚠️  Warning: schema/$schema not found, skipping..."
  fi
done

# Step 5: Upload Prompt templates to Rule Layer
echo "\n5️⃣ Uploading Prompt templates to Rule Layer..."
for prompt in prompt-ingest.md prompt-compile.md; do
  if [ -f "prompts/$prompt" ]; then
    echo "Uploading $prompt..."
    dino wiki ingest "$RULE_BOX_ID" --file "prompts/$prompt"
  else
    echo "⚠️  Warning: prompts/$prompt not found, skipping..."
  fi
done

# Step 6: Verify three-tier structure
echo "\n6️⃣ Verifying three-tier structure..."
dino box list
dino wiki status

echo "\n✅ Three-tier knowledge base setup complete!"
echo "\n📊 Structure:"
echo "  - Material Layer (素材层-原始素材): $MATERIAL_BOX_ID"
echo "  - Compile Layer (六代理共享知识库): existing"
echo "  - Rule Layer (规则层-Schema规则): $RULE_BOX_ID"
