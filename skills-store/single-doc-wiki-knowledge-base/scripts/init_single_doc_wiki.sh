#!/bin/bash
# Initialize single-doc-wiki knowledge base structure

set -e

BASE_DIR="$HOME/.openclaw/single-doc-wiki"

echo "Creating directory structure..."
mkdir -p "$BASE_DIR/materials/images"
mkdir -p "$BASE_DIR/rules"
mkdir -p "$BASE_DIR/.state"

cd "$BASE_DIR"

echo "Initializing Git repository..."
if [ ! -d .git ]; then
  git init
  echo "Git repository initialized"
else
  echo "Git repository already exists"
fi

echo "Creating .gitignore..."
cat > .gitignore << 'EOF'
.state/
*.tmp
*.swp
.DS_Store
EOF

echo "Creating initial MASTER.md template..."
if [ ! -f MASTER.md ]; then
  cat > MASTER.md << 'EOF'
---
title: "知识库"
created: $(date +%Y-%m-%d)
updated: $(date +%Y-%m-%d)
version: 0.1.0
total_materials: 0
total_sections: 0
---

# 知识库

## 📚 目录

---

## 📑 素材索引

| 日期 | 关键词 | 分类 | 文件 |
|------|--------|------|------|

## 📊 统计信息

- 总素材数：0
- 总分类数：0
- 最后更新：$(date +%Y-%m-%d)
EOF
  echo "MASTER.md created"
else
  echo "MASTER.md already exists, skipping"
fi

echo "Creating rules/SCHEMA.md..."
if [ ! -f rules/SCHEMA.md ]; then
  cat > rules/SCHEMA.md << 'EOF'
# 大纲结构定义

## 第一层分类（必须 MECE）
1. 分类A
2. 分类B
3. 分类C
4. 其他

## 分类规则
- 每个分类必须有明确定义
- 同层级分类必须互斥
- 必须有"其他"兜底分类
EOF
  echo "rules/SCHEMA.md created"
fi

echo "Creating rules/METADATA.md..."
if [ ! -f rules/METADATA.md ]; then
  cat > rules/METADATA.md << 'EOF'
# 元数据规范

## MASTER.md Frontmatter
- title: 知识库名称（必填）
- created: 创建日期（YYYY-MM-DD）
- updated: 最后更新日期（YYYY-MM-DD）
- version: 版本号（语义化版本）
- total_materials: 素材总数
- total_sections: 分类总数

## 素材文件 Frontmatter
- title: 素材标题（必填）
- date: 创建日期（YYYY-MM-DD）
- keywords: 关键词列表（必填）
- linked_section: 关联分类编号（必填）
- source: 来源 URL（可选）
- author: 作者（可选）
- tags: 标签列表（可选）
EOF
  echo "rules/METADATA.md created"
fi

echo "Creating rules/OPERATIONS.md..."
if [ ! -f rules/OPERATIONS.md ]; then
  cat > rules/OPERATIONS.md << 'EOF'
# 操作规范

## 1. 新增素材
1. 提取关键词（至少 3 个）
2. 匹配分类（使用 SCHEMA.md）
3. 生成素材文件（命名规则：YYYY-MM-DD-关键词.md）
4. 更新 MASTER.md（插入要点 + 双向链接）
5. 更新索引（materials/ 索引表）
6. Git commit

## 2. 更新现有内容
1. 检测冲突（与现有内容对比）
2. 合并策略（追加/替换/标记冲突）
3. 更新版本号（MASTER.md frontmatter）
4. Git commit

## 3. 删除素材
1. 从 MASTER.md 移除引用
2. 删除或归档素材文件
3. 更新索引
4. Git commit

## 4. 重构分类
1. 备份 MASTER.md
2. 更新 SCHEMA.md
3. 重新映射所有素材
4. 更新 MASTER.md
5. 验证 MECE
6. Git commit
EOF
  echo "rules/OPERATIONS.md created"
fi

echo "Creating rules/FORMATS.md..."
if [ ! -f rules/FORMATS.md ]; then
  cat > rules/FORMATS.md << 'EOF'
# 格式规范

## 标题层级
- H1：知识库名称（唯一）
- H2：第一层分类
- H3：第二层分类
- H4：第三层分类
- H5：要点标题（可选）

## 链接格式
- 素材链接：`[[→ 素材](materials/YYYY-MM-DD-关键词.md)]`
- 图片链接：`![描述](materials/images/YYYY-MM-DD-文件名.png)`
- 内部跳转：`[文本](#section-id)`

## 列表格式
- 要点列表：使用 `-` 无序列表
- 步骤列表：使用 `1.` 有序列表
- 嵌套列表：缩进 2 空格

## 表格格式
- 索引表：| 日期 | 关键词 | 分类 | 文件 |
- 对齐方式：左对齐
- 必须有表头
EOF
  echo "rules/FORMATS.md created"
fi

echo "Creating initial state files..."
echo '[]' > .state/index.json
echo '{}' > .state/outline.json

echo "Making initial Git commit..."
git add .
git commit -m "Initial commit: single-doc-wiki structure" || echo "Nothing to commit"

echo ""
echo "✅ Single-doc-wiki knowledge base initialized at: $BASE_DIR"
echo ""
echo "Next steps:"
echo "1. Edit rules/SCHEMA.md to define your classification structure"
echo "2. Start adding materials using the defined workflow"
echo "3. Use Git to track all changes"
