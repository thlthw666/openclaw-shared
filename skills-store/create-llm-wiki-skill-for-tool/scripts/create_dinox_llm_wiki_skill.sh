#!/bin/bash
# Create DinoX LLM Wiki skill structure

set -e

SKILL_DIR="$HOME/.openclaw/skills/dinox-llm-wiki"

echo "Creating DinoX LLM Wiki skill directory..."
mkdir -p "$SKILL_DIR"

echo "Creating SKILL.md..."
cat > "$SKILL_DIR/SKILL.md" << 'EOF'
---
name: "dinox-llm-wiki"
description: "使用 DinoX CLI 管理个人 LLM Wiki 知识库。支持知识摄入、查询、一致性检查和对话归档。"
metadata: { "openclaw": { "emoji": "📚" } }
---

# DinoX LLM Wiki 知识库管理

使用 DinoX CLI 构建和维护个人 LLM Wiki 知识库。

## 初始化 Wiki

创建知识库盒子并初始化核心文件：

```bash
# 创建盒子
dinox box create llm-wiki

# 创建核心文件
dinox note create schema.md --box llm-wiki --tags meta
dinox note create index.md --box llm-wiki --tags meta
dinox note create log.md --box llm-wiki --tags meta
```

## 知识摄入（Ingest）

```bash
# 摄入新知识
dinox note create "主题名称.md" --box llm-wiki --tags 领域,子领域

# 添加交叉引用
echo "参见：[[相关主题]]" >> 主题名称.md
```

## 知识查询（Query）

```bash
# 按标签查询
dinox note list --box llm-wiki --tags 领域

# 全文搜索
dinox note search "关键词" --box llm-wiki
```

## 一致性检查（Lint）

```bash
# 列出所有笔记，检查孤立页面
dinox note list --box llm-wiki --format json
```

## 归档对话（Archive）

```bash
# 创建对话归档
dinox note create "对话-$(date +%Y-%m-%d).md" --box llm-wiki --tags 对话归档
```

## 云端同步

```bash
# 同步到云端
dinox sync push --box llm-wiki

# 从云端拉取
dinox sync pull --box llm-wiki
```
EOF

echo "Creating metadata.json..."
cat > "$SKILL_DIR/metadata.json" << 'EOF'
{
  "name": "dinox-llm-wiki",
  "version": "1.0.0",
  "description": "DinoX CLI LLM Wiki 知识库管理技能",
  "author": "openclaw",
  "tags": ["dinox", "wiki", "knowledge-management"],
  "dependencies": {
    "dinox-cli": ">=1.0.0"
  }
}
EOF

echo "✅ DinoX LLM Wiki skill created at: $SKILL_DIR"
echo "Files created:"
ls -lh "$SKILL_DIR"
