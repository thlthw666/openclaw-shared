# Dinox Wiki 三层知识库架构参考

## 架构概述

三层知识库架构将知识管理分为三个层级：

```
素材层（原始素材）
    ↓ 摄入
编译层（蒸馏知识）
    ↓ 查询
规则层（Schema + Prompt）
```

## Box 结构定义

### 素材层
```yaml
name: "素材层-原始素材"
description: "存放未经处理的原始素材，如文章、文档、网页等"
purpose: "保持内容的完整性和可追溯性"
```

### 编译层
```yaml
name: "六代理共享知识库"
description: "存放经过两步 CoT 处理后的蒸馏知识"
purpose: "提供高质量、结构化的知识检索"
```

### 规则层
```yaml
name: "规则层-Schema规则"
description: "存放 Schema 模板和 Prompt 模板"
purpose: "指导知识处理流程，确保一致性"
content:
  - 5 个 Schema 模板（article, note, concept, skill, query）
  - 2 个 Prompt 模板（ingest, compile）
```

## 核心命令

### 创建 Box
```bash
# 素材层
dino box create "素材层-原始素材" --description "存放未经处理的原始素材"

# 规则层
dino box create "规则层-Schema规则" --description "存放 Schema 模板和 Prompt 模板"
```

### 上传规则到规则层
```bash
# 上传 Schema 模板
dino wiki ingest <规则层Box ID> --file schema-article.md
dino wiki ingest <规则层Box ID> --file schema-note.md
dino wiki ingest <规则层Box ID> --file schema-concept.md
dino wiki ingest <规则层Box ID> --file schema-skill.md
dino wiki ingest <规则层Box ID> --file schema-query.md

# 上传 Prompt 模板
dino wiki ingest <规则层Box ID> --file prompt-ingest.md
dino wiki ingest <规则层Box ID> --file prompt-compile.md
```

### 移动笔记到不同层级
```bash
# 从编译层移动到素材层
dino note move <笔记ID> <素材层Box ID>

# 从素材层移动到编译层（编译后）
dino note move <笔记ID> <编译层Box ID>
```

### 验证结构
```bash
# 查看所有 Box
dino box list

# 查看知识库状态
dino wiki status
```

## 使用流程

| 用户操作 | 系统执行 | 涉及层级 |
|----------|----------|----------|
| `摄入文章到素材层 <url>` | 存入素材层原始素材 | 素材层 |
| `编译这个素材` | 从素材层取出，两步 CoT 处理后存入编译层 | 素材层 → 编译层 |
| `查询知识 <问题>` | 从编译层检索 | 编译层 |
| `更新规则` | 在规则层修改 Schema/Prompt | 规则层 |

## Schema 模板结构

### article（文章类素材）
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

### note（笔记类素材）
```markdown
---
type: note
source: string
created_at: date
tags: [string]
---

# 主题

# 核心内容

# 关联知识
```

### concept（概念类知识）
```markdown
---
type: concept
name: string
category: string
related_concepts: [string]
---

# 定义

# 特征

# 应用场景
```

### skill（技能类知识）
```markdown
---
type: skill
name: string
difficulty: string
prerequisites: [string]
---

# 技能描述

# 步骤

# 注意事项
```

### query（查询记录）
```markdown
---
type: query
question: string
asked_at: date
sources: [string]
---

# 问题

# 答案

# 来源
```

## Prompt 模板

### ingest（摄入素材）
```markdown
# 摄入素材提示词

你是一个知识摄入专家。请对以下原始素材进行初步处理：

## 任务
- 提取元数据（标题、作者、来源、日期）
- 识别内容类型（文章/笔记/文档）
- 生成简短摘要（100字以内）
- 提取关键标签（3-5个）

输出格式：遵循对应的 Schema 模板
```

### compile（编译素材）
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

## 常见问题

### 微信公众号文章无法直接读取

**原因**：微信公众号页面使用 JS 动态加载内容，直接 HTTP 请求无法获取完整内容。

**解决方案**：
1. 使用浏览器工具（如 Puppeteer）获取渲染后的页面内容
2. 或手动复制文章内容后创建 wiki 页面

### 上下文使用率持续过高但 Flush 失败

**原因**：`plugins.allow` 配置中缺少 `session` 权限，导致 CLI flush 命令被阻止。

**解决方案**：
1. 检查 `plugins.allow` 配置，添加 `session` 权限
2. 或在上下文持续过高时手动执行 flush
3. 如果 Flush 无效，需要启用 Compaction 功能才能有效降低上下文使用率

### 原始文章被直接摄入到编译层

**原因**：没有明确指定目标 Box，默认摄入到编译层。

**解决方案**：
1. 使用 `dino note move <笔记ID> <素材层Box ID>` 移动到素材层
2. 或在摄入时明确指定素材层 Box ID

## 验证清单

创建完成后，验证以下内容：

- [ ] 素材层 Box 已创建
- [ ] 编译层 Box 已存在（六代理共享知识库）
- [ ] 规则层 Box 已创建
- [ ] 规则层包含 5 个 Schema 模板
- [ ] 规则层包含 2 个 Prompt 模板
- [ ] 可以成功移动笔记到不同层级
- [ ] `dino box list` 显示三个 Box
- [ ] `dino wiki status` 显示正确的笔记数量