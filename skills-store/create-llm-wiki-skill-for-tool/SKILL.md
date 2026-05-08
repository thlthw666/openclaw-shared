---
name: "dinox-llm-wiki-skill-creation"
description: "如何为 DinoX CLI 创建 LLM Wiki 技能文档。当用户提到为 DinoX 创建知识库技能、参考其他 Wiki 技能模板生成 DinoX 版本、需要建立 DinoX 专属的知识管理系统、想让 DinoX 自己管理知识库、或者提到 'dinox wiki'、'dinox 知识库'、'dinox llm'、'参照 youdaonote-wiki 创建 dinox 版本'等关键词时使用。也适用于需要分析现有 Wiki 技能模板并适配到新工具的场景。"
metadata: { "openclaw": { "emoji": "📚" } }
---

# 为 DinoX CLI 创建 LLM Wiki 技能

帮助你基于参考模板为 DinoX CLI 创建专属的 LLM Wiki 知识管理技能文档，使 DinoX 能够自主管理本地和云端的知识库。

## 何时使用此技能

- 需要为 DinoX CLI 创建知识库管理能力
- 想参考现有 Wiki 技能模板（如 youdaonote-wiki）生成适配版本
- 需要让 DinoX 自己管理笔记、标签、盒子（box）的知识体系
- 想建立基于 DinoX 本地存储 + 云端同步的知识管理系统

## 步骤

### 1. 下载并分析参考模板

下载参考的 Wiki 技能压缩包并解压分析：

```bash
# 下载参考模板
curl -o /tmp/youdaonote-llm-wiki-skill-latest.zip \
  https://artifact.lx.netease.com/download/youdaonote-cli/youdaonote-llm-wiki-skill-latest.zip

# 解压到临时目录
unzip /tmp/youdaonote-llm-wiki-skill-latest.zip -d /tmp/youdaonote-wiki-skill/
```

**为什么这样做**：参考模板包含了成熟的 Wiki 技能结构（SKILL.md + metadata.json），可以作为蓝本快速适配。

### 2. 读取目标工具文档

读取 DinoX CLI 的技能文档，理解其核心概念：

```bash
cat ~/.openclaw/skills/dinox-cli/SKILL.md
```

**关键概念**：
- **box（盒子）**：DinoX 的知识库容器，类似文件夹但支持云端同步
- **tags（标签）**：笔记分类方式，比文件夹路径更灵活
- **本地 + 云端**：DinoX 同时支持本地存储和云端同步

**为什么这样做**：必须理解目标工具的独特机制，才能生成准确适配的技能文档。

### 3. 生成技能文档结构

创建技能目录并生成核心文件：

```bash
mkdir -p ~/.openclaw/skills/dinox-llm-wiki/
```

**SKILL.md 必须包含的核心部分**：

1. **Frontmatter**（元数据）
```yaml
---
name: "dinox-llm-wiki"
description: "使用 DinoX CLI 管理个人 LLM Wiki 知识库..."
---
```

2. **初始化 Wiki**
```bash
# 创建知识库盒子
dinox box create llm-wiki

# 初始化核心文件
dinox note create schema.md --box llm-wiki --tags meta
dinox note create index.md --box llm-wiki --tags meta
dinox note create log.md --box llm-wiki --tags meta
```

3. **知识摄入（Ingest）**
```bash
# 摄入新知识
dinox note create "主题名称.md" --box llm-wiki --tags 领域,子领域
```

4. **知识查询（Query）**
```bash
# 按标签查询
dinox note list --box llm-wiki --tags 领域

# 全文搜索
dinox note search "关键词" --box llm-wiki
```

5. **一致性检查（Lint）**
```bash
# 列出所有笔记，检查孤立页面
dinox note list --box llm-wiki --format json
```

6. **归档对话（Archive）**
```bash
# 创建对话归档
dinox note create "对话-YYYY-MM-DD.md" --box llm-wiki --tags 对话归档
```

**为什么这样做**：完整的技能文档必须覆盖知识库的全生命周期（初始化、摄入、查询、维护、归档）。

### 4. 生成 metadata.json

创建元数据文件：

```json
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
```

**为什么这样做**：metadata.json 提供机器可读的技能信息，便于版本管理和依赖检查。

### 5. 上传到飞书云盘

如果需要分享给用户，上传附件到飞书：

```bash
# 确保用户已完成飞书授权
# 上传技能文件
```

**为什么这样做**：遵循规则——不在对话中发送无法打开的 .md 文档，必须创建飞书文档或上传附件。

## 陷阱与解决方案

### ❌ 直接复制 youdaonote-wiki 的命令

**为什么失败**：youdaonote 使用文件夹路径，DinoX 使用 box + tags，存储机制完全不同。

**✅ 正确做法**：
- youdaonote 的 `--dir /path/to/folder` → DinoX 的 `--box llm-wiki`
- youdaonote 的文件夹层级 → DinoX 的 `--tags 领域,子领域`
- youdaonote 的云端笔记 ID → DinoX 的本地路径 + 云端同步

### ❌ 忽略 DinoX 的云端同步机制

**为什么失败**：DinoX 的 box 支持云端同步，如果不说明同步策略，用户可能遇到冲突。

**✅ 正确做法**：在技能文档中明确说明：
```bash
# 同步到云端
dinox sync push --box llm-wiki

# 从云端拉取
dinox sync pull --box llm-wiki
```

### ❌ 在对话中直接发送 .md 文件内容

**为什么失败**：用户无法直接打开对话中的 markdown 文本。

**✅ 正确做法**：
1. 创建飞书文档并分享链接
2. 或上传附件到飞书云盘
3. 只在用户明确要求"给我看代码"时才直接发送

## 关键代码和配置

### SKILL.md 完整模板

```markdown
---
name: "dinox-llm-wiki"
description: "使用 DinoX CLI 管理个人 LLM Wiki 知识库。支持知识摄入、查询、一致性检查和对话归档。"
metadata: { "openclaw": { "emoji": "📚" } }
---

# DinoX LLM Wiki 知识库管理

使用 DinoX CLI 构建和维护个人 LLM Wiki 知识库。

## 初始化 Wiki

创建知识库盒子并初始化核心文件：

\`\`\`bash
# 创建盒子
dinox box create llm-wiki

# 创建核心文件
dinox note create schema.md --box llm-wiki --tags meta
dinox note create index.md --box llm-wiki --tags meta
dinox note create log.md --box llm-wiki --tags meta
\`\`\`

## 知识摄入（Ingest）

\`\`\`bash
# 摄入新知识
dinox note create "主题名称.md" --box llm-wiki --tags 领域,子领域

# 添加交叉引用
echo "参见：[[相关主题]]" >> 主题名称.md
\`\`\`

## 知识查询（Query）

\`\`\`bash
# 按标签查询
dinox note list --box llm-wiki --tags 领域

# 全文搜索
dinox note search "关键词" --box llm-wiki

# 查看笔记内容
dinox note show "主题名称.md" --box llm-wiki
\`\`\`

## 一致性检查（Lint）

\`\`\`bash
# 列出所有笔记
dinox note list --box llm-wiki --format json

# 检查孤立页面（无标签或无引用）
# 检查矛盾陈述（需要人工审查）
\`\`\`

## 归档对话（Archive）

\`\`\`bash
# 创建对话归档
dinox note create "对话-YYYY-MM-DD.md" --box llm-wiki --tags 对话归档

# 添加对话内容
cat > "对话-YYYY-MM-DD.md" << 'EOF'
# 对话归档 - YYYY-MM-DD

## 主题
...

## 关键要点
...
EOF
\`\`\`

## 云端同步

\`\`\`bash
# 推送到云端
dinox sync push --box llm-wiki

# 从云端拉取
dinox sync pull --box llm-wiki
\`\`\`
```

### metadata.json 模板

```json
{
  "name": "dinox-llm-wiki",
  "version": "1.0.0",
  "description": "DinoX CLI LLM Wiki 知识库管理技能",
  "author": "openclaw",
  "tags": ["dinox", "wiki", "knowledge-management"],
  "dependencies": {
    "dinox-cli": ">=1.0.0"
  },
  "created_at": "2025-01-XX",
  "updated_at": "2025-01-XX"
}
```

## 环境和前置条件

- **DinoX CLI**: >= 1.0.0
- **操作系统**: macOS/Linux（DinoX 支持的平台）
- **权限**: 读写 `~/.openclaw/skills/` 目录
- **可选**: 飞书账号授权（用于上传附件）

## 与 youdaonote-wiki 的核心差异

| 特性 | youdaonote-wiki | dinox-wiki |
|------|-----------------|------------|
| **存储位置** | 有道云笔记云端 | DinoX 本地 + 云端同步 |
| **知识库标识** | 文件夹路径 | box（盒子） |
| **笔记分类** | 文件夹层级 | tags（标签） |
| **命令前缀** | `youdaonote` | `dinox` |
| **同步机制** | 自动云端 | 手动 push/pull |

## Companion files

- `scripts/create_dinox_llm_wiki_skill.sh` — automation script
- `scripts/initialize_dinox_wiki.sh` — automation script