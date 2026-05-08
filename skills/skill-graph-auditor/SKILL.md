---
description: 'Skill 体检与碎片化工具。每日扫描所有 SKILL.md，检测体积超标、缺少 YAML description、索引缺失等问题，生成体检报告并提供自动碎片化改造能力。


  触发场景：用户需要管理、创建、搜索技能时


  关键词：skill、graph、auditor'
metadata:
  requires:
    commands:
    - python3
    - bash
name: skill-graph-auditor
---



# Skill Graph Auditor

自动化 Skill 体检 + 碎片化改造工具，基于 Skill Graph 理念优化 token 经济学。


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 核心命令

```bash
# 体检扫描（生成报告）
bash skills/skill-graph-auditor/auditor.sh [skills_dir]

# 碎片化改造（按二级标题自动拆分超标 SKILL.md）
bash skills/skill-graph-auditor/fragmenter.sh <skill_name> [skills_dir]

# 改造后验证（检查碎片覆盖率、索引完整性）
bash skills/skill-graph-auditor/validator.sh [skills_dir]

# description 语义润色（纯文本分析，质量有限，建议 agent 手动润色）
bash skills/skill-graph-auditor/refine-descriptions.sh <skill_name> [skills_dir]
```

## 体检标准

| 指标 | 健康 | 警告 | 超标 |
|------|------|------|------|
| SKILL.md 行数 | <200 | 200-400 | >400 |
| SKILL.md 字节 | <8K | 8-16K | >16K |
| YAML description | 有 | — | 无 |
| references/ 碎片 | 有(大文件) | — | 无(大文件) |
| description 质量 | 语义提炼 | — | 占位符/机械截取 |

## 参考文档索引

| 文件 | 描述 | 何时读取 |
|------|------|----------|
| templates/skill-index.md | 瘦身后 SKILL.md 的标准模板，含 description 质量标准 | 执行碎片化改造时 |
| reports/*.json | 体检报告（自动生成） | 查看扫描结果时 |
| reports/*.summary.md | 体检摘要（人类可读） | 快速了解体检结果时 |
| references/skill-search-mechanism.md | Skill Search 机制（来自 MoliBot 改造经验） | 理解显式调用 vs 隐式调用时 |

## 设计原理

基于 Skill Graph（技能图谱）理念和 Ars Contexta 的渐进式披露原则：
- SKILL.md 只做索引和路由，不堆内容
- 详细内容拆到 references/ 下的碎片文件
- 每个碎片有 YAML description，必须是语义提炼而非机械截取
- 索引表含三列：文档、描述、何时读取
- agent 按需加载碎片，而非一次性灌入全部内容

## Description 质量是核心

description 决定了 agent 路由精度。低质量 description = agent 无法判断该不该读某个文件 = 要么全读（浪费 token）要么漏读（信息缺失）。

fragmenter.sh 生成的 description 是占位符，必须由 agent 手动润色。这不是 bug，是设计决策——语义提炼需要理解内容，纯文本处理做不到。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.