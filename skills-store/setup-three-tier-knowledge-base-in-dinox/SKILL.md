---
name: "setup-three-tier-knowledge-base-in-dinox"
description: "如何在 Dinox Wiki 中建立三层知识库架构（素材层、编译层、规则层）。当用户提到建立知识库结构、三层架构、素材层编译层规则层、知识管理体系、原始素材存储、知识蒸馏流程、Schema 规则管理、摄入文章到不同层级、移动笔记到素材层、建立 Box 结构、或任何涉及分层知识管理的场景时使用。即使用户没有明确说'三层'，但描述了'原始素材'、'处理后的知识'、'规则模板'等概念，也应该触发此技能。"
metadata: { "openclaw": { "emoji": "📚" } }
---

# 在 Dinox Wiki 中建立三层知识库架构

帮助你在 Dinox 中实现完整的三层知识管理体系：素材层存放原始内容，编译层存放蒸馏后的知识，规则层存放 Schema 和 Prompt 模板。

## 何时使用此技能

- 需要建立结构化的知识管理体系，区分原始素材和处理后的知识
- 想要实现知识的分层存储和处理流程（摄入 → 编译 → 查询）
- 需要管理 Schema 模板和 Prompt 模板，指导知识处理流程
- 希望将已有的笔记按照层级重新组织（如将文章从编译层移回素材层）

## 步骤

### 1. 检查现有 Box 结构

首先查看 Dinox 中已有的 Box，确认是否已存在编译层（如"六代理共享知识库"）：

```bash
dino box list
```

**为什么这样做**：避免重复创建 Box，并了解现有知识库的内容分布。

### 2. 创建素材层 Box

创建用于存放原始素材的 Box：

```bash
dino box create "素材层-原始素材" --description "存放未经处理的原始素材，如文章、文档、网页等"
```

**为什么这样做**：素材层是知识处理的起点，存放所有未经加工的原始内容，保持内容的完整性和可追溯性。

### 3. 创建规则层 Box

创建用于存放 Schema 和 Prompt 模板的 Box：

```bash
dino box create "规则层-Schema规则" --description "存放 Schema 模板和 Prompt 模板，指导知识处理流程"
```

**为什么这样做**：规则层定义了知识处理的标准和流程，将规则与知识内容分离，便于统一管理和更新。

### 4. 上传 Schema 模板到规则层

将 5 个 Schema 模板上传到规则层：

- `schema-article.md` - 文章类素材的结构定义
- `schema-note.md` - 笔记类素材的结构定义
- `schema-concept.md` - 概念类知识的结构定义
- `schema-skill.md` - 技能类知识的结构定义
- `schema-query.md` - 查询记录的结构定义

```bash
dino wiki ingest <规则层Box ID> --file schema-article.md
dino wiki ingest <规则层Box ID> --file schema-note.md
# ... 依次上传其他 Schema
```

**为什么这样做**：Schema 定义了不同类型知识的标准结构，确保知识处理的一致性和可检索性。

### 5. 上传 Prompt 模板到规则层

将 2 个 Prompt 模板上传到规则层：

- `prompt-ingest.md` - 摄入素材时的处理提示词
- `prompt-compile.md` - 编译素材时的蒸馏提示词

```bash
dino wiki ingest <规则层Box ID> --file prompt-ingest.md
dino wiki ingest <规则层Box ID> --file prompt-compile.md
```

**为什么这样做**：Prompt 模板指导 LLM 如何处理不同阶段的知识，确保处理质量和一致性。

### 6. 验证三层结构

检查三层 Box 的内容数量：

```bash
dino box list
dino wiki status
```

确认：
- 素材层：存放原始素材
- 编译层：存放已处理的笔记
- 规则层：包含 7 条规则（5 个 Schema + 2 个 Prompt）

### 7. 移动笔记到正确的层级（如需要）

如果有笔记需要从编译层移回素材层：

```bash
dino note move <笔记ID> <素材层Box ID>
```

**为什么这样做**：确保每个笔记都在正确的层级，原始素材应该在素材层，只有经过两步 CoT 处理后的内容才应该在编译层。

## 陷阱与解决方案

### ❌ 只创建了 Schema 模板文件，但没有建立实际的 Box 结构

**为什么会失败**：Schema 模板只是规则定义，如果没有对应的 Box 结构，无法实现分层存储和处理流程。

**✅ 正确做法**：先创建三个 Box（素材层、编译层、规则层），再将 Schema 和 Prompt 模板上传到规则层 Box 中。

### ❌ 将原始文章直接摄入到编译层

**为什么会失败**：编译层应该存放经过两步 CoT 处理后的蒸馏知识，直接摄入原始文章会混淆层级定义。

**✅ 正确做法**：
1. 原始文章先摄入到素材层
2. 使用 `编译这个素材` 命令，执行两步 CoT 处理
3. 处理后的知识自动存入编译层

### ❌ 微信公众号文章无法直接读取

**为什么会失败**：微信公众号页面使用 JS 动态加载内容，直接 HTTP 请求无法获取完整内容。

**✅ 正确做法**：使用浏览器工具（如 Puppeteer）获取渲染后的页面内容，或手动复制文章内容后创建 wiki 页面。

### ❌ 上下文使用率持续过高（>70%）但 Flush 失败

**为什么会失败**：`plugins.allow` 配置中缺少 `session` 权限，导致 CLI flush 命令被阻止。

**✅ 正确做法**：
1. 检查 `plugins.allow` 配置，添加 `session` 权限
2. 或在上下文持续过高时手动执行 flush
3. 如果 Flush 无效，需要启用 Compaction 功能才能有效降低上下文使用率

## 关键代码和配置

### 三层 Box 结构定义

```yaml
# 素材层
name: "素材层-原始素材"
description: "存放未经处理的原始素材，如文章、文档、网页等"
purpose: "保持内容的完整性和可追溯性"

# 编译层
name: "六代理共享知识库"
description: "存放经过两步 CoT 处理后的蒸馏知识"
purpose: "提供高质量、结构化的知识检索"

# 规则层
name: "规则层-Schema规则"
description: "存放 Schema 模板和 Prompt 模板"
purpose: "指导知识处理流程，确保一致性"
```

### 使用方式定义

| 用户说 | 系统执行 | 涉及层级 |
|--------|----------|----------|
| `摄入文章到素材层 <url>` | 存入素材层原始素材 | 素材层 |
| `编译这个素材` | 从素材层取出，两步 CoT 处理后存入编译层 | 素材层 → 编译层 |
| `查询知识 <问题>` | 从编译层检索 | 编译层 |
| `更新规则` | 在规则层修改 Schema/Prompt | 规则层 |

### Schema 模板示例（article）

```markdown
---
type: article
source_url: string
title: string
author: string
publish_date: date
---

# 核心观点
- 观点1
- 观点2

# 关键信息
- 信息1
- 信息2

# 相关概念
- 概念1: 定义
- 概念2: 定义
```

### Prompt 模板示例（compile）

```markdown
# 编译素材提示词

你是一个知识蒸馏专家。请对以下原始素材进行两步 CoT 处理：

## 第一步：提取核心信息
- 识别主题和核心观点
- 提取关键概念和定义
- 标注重要数据和引用

## 第二步：结构化整理
- 按照 Schema 模板组织内容
- 建立概念之间的关联
- 生成摘要和标签

输出格式：遵循 schema-note.md 定义的结构
```

## 环境和前置条件

- Dinox CLI 已安装并配置
- 有权限创建 Box 和上传笔记
- （可选）LLM API 已配置，用于自动生成摘要
- （可选）浏览器自动化工具（如 Puppeteer），用于读取微信公众号文章

## 配套文件

- `schema/schema-article.md` - 文章类素材的结构定义
- `schema/schema-note.md` - 笔记类素材的结构定义
- `schema/schema-concept.md` - 概念类知识的结构定义
- `schema/schema-skill.md` - 技能类知识的结构定义
- `schema/schema-query.md` - 查询记录的结构定义
- `prompts/prompt-ingest.md` - 摄入素材时的处理提示词
- `prompts/prompt-compile.md` - 编译素材时的蒸馏提示词

## Companion files

- `scripts/setup_three_tier_knowledge_base.sh` — automation script
- `references/dinox-three-tier-architecture.md` — reference documentation