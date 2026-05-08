---
description: Use when building multi-source web research that must combine search
  engines and crawler adapters (web, wechat, rss, video, github, social) without changing
  existing deep-research skill.
metadata: {}
name: crawler-search
---



# 爬虫搜索（Crawler Search）

给 `deep-research` 前面加一层 **Source Router + Adapter** 采集层：研究闭环继续复用，数据源接入单独扩展。

当前推荐分层：
- `crawler-search`：采集总线（router + adapters）
- `grok-search` / `search` / `web` / `rss` / `github` 等：具体来源能力
- `deep-research`：提炼、反思、报告

其中 `grok-search` 应作为 `crawler-search` 的独立 adapter 接入，而不是继续把搜索逻辑塞回 `deep-research` 本体。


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


## 何时使用

- 一次研究里混合了搜索词和多种 URL
- 需要同时接网页、微信、RSS、视频、GitHub 等来源
- 需要某个来源失败时自动降级，而不是整条链路中断
- 需要扩新数据源，但不想改 `deep-research` 主流程
- 需要把实时/昂贵搜索源（如 Grok）接入现有研究链路，并保留显式回退

## 工作流

1. `collect.mjs` 统一输入
2. `source_router.mjs` 选路
3. `adapters/*.mjs` 执行采集
4. `run_pipeline.mjs` 复用 `deep-research` 的提炼与报告

## References

- `references/usage.md`：命令行用法、输入格式、产物说明
- `references/adapters.md`：当前适配器、降级策略、统一输出字段
- `references/architecture.md`：数据流、Adapter 约定、扩展步骤

## 约束

- 不改动 `~/.openclaw/skills/deep-research/*`
- 任一 adapter 失败只记错误，不中断整体流程
- 不可用 adapter 自动降级到可用来源
- URL 输入优先按域名来源选路，不因 `engine=grok` 被强行送进 Grok adapter
- Grok 更适合线索发现，不直接替代权威原文或最终证据


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.