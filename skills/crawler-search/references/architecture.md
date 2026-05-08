---
description: Crawler Search 的数据流、Adapter 约定与扩展步骤说明。
---

# Crawler Search 架构说明

## 目标

- 不改动 `deep-research` 技能
- 以插件层方式扩展采集源
- 统一输出结构，复用 deep-research 的提炼和报告阶段
- 明确保持“采集层 / 研究层”分离：新增搜索源优先进入 `crawler-search`，而不是回塞到 `deep-research`

## 数据流

1. `run_pipeline.mjs`
2. `collect.mjs`
3. `source_router.mjs` 选路
4. `adapters/*.mjs` 执行采集
5. 生成 `*.search.json`
6. 复用 `deep-research/extract_learnings.mjs`
7. 复用 `deep-research/render_report.mjs`

当前推荐链路：

`用户问题`
→ `crawler-search（source router + adapters）`
→ `grok / search / web / rss / github / video / wechat / exa`
→ `统一 search.json`
→ `deep-research.extract_learnings`
→ `deep-research.render_report`

## Grok Integration Rule

- `grok-search` 不是直接并进 `deep-research`
- 而是通过 `crawler-search` 的 `grok` adapter 进入采集层
- URL 输入不走 Grok adapter；Grok 只用于文本查询的实时线索发现
- Grok 失败时，优先尝试返回本地旧缓存（stale cache fallback）；没有缓存时再按 `grok -> search` 显式回退

## Adapter 约定

输入参数：
- `query`
- `url`
- `researchGoal`
- `maxResults`
- `timeoutMs`
- `engine`

输出数组字段：
- `title`
- `url`
- `snippet`
- `content`
- `source`
- `score`
- `fetchedAt`
- `metadata`

建议保留额外运行指标（由 collect 层附加）：
- `fallbackLevel`
- `metrics.adapters[*].latencyMs`
- `metrics.adapters[*].errorType`
- `metrics.adapters[*].cacheHit`
- `stats.runtime.outcomeBreakdown`（如 `grok_live` / `grok_fresh_cache` / `grok_stale_cache_fallback` / `search_fallback_after_grok`）
- `stats.runtime.cache` / `stats.runtime.fallback` / `stats.runtime.adapterBreakdown`

## 新增 Adapter 步骤

1. 新建 `adapters/<name>_adapter.mjs`
2. 导出 `collectWith<Name>Adapter(payload)`
3. 在 `adapters/index.mjs` 注册
4. 在 `source_router.mjs` 加路由规则
