---
title: 洁癖 — Neat-Freak
description: 会话结束后对项目文档和记忆进行洁癖级审查与同步，确保知识体系不腐烂
tags: [knowledge, sync, docs, memory, cleanup]
agent: [all]
---

# 洁癖 — Knowledge Base Neat-Freak

> 跨平台 SKILL.md，遵循开放 Agent Skill 规范。

## 定位

会话结束后对项目文档（CLAUDE.md、README.md、docs/）和 Agent 记忆进行**洁癖级审查与同步**，确保知识体系始终干净、准确、对新人友好。

## 核心能力

| 层级 | 受众 | 职责 |
|------|------|------|
| Agent 记忆系统 | Agent 自己跨会话 | 个人偏好、项目事实、跨项目 reference |
| CLAUDE.md / AGENTS.md | 当前项目 AI | 项目约定、结构、红线、环境变量、路由清单 |
| docs/ + README.md | 其他人（人类同事、下游开发者） | 接入指南、架构图、运维手册 |

## 触发词

`sync up` / `tidy up docs` / `update memory` / `/sync` / `/neat` / `同步一下` / `整理文档` / `整理一下` / `更新记忆` / `梳理一下` / `收尾` / `新人能直接上手`

## 执行流程

1. **盘点现状**：枚举记忆文件 + 项目 docs + 全局配置
2. **变更影响矩阵**：识别新事实会波及哪些文档层级
3. **实际修改**：Edit/Write/删除，顺序 docs → CLAUDE.md → 记忆
4. **自检清单**：逐项检查是否漏改
5. **变更摘要**：给用户简洁报告

## 关键约束

- 合并优于追加
- 删除优于保留（完成计划、推翻决策、过期上下文→删）
- 精确优于冗长
- 绝对时间（`2026-04-29`，不写"今天"）
- 跨项目改动：**上下游两边的 docs 都要对齐**

## 参考

- `references/sync-matrix.md` — 变更类型 → 要改哪些文件
- `references/agent-paths.md` — 各平台记忆路径速查
