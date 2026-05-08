---
description: Crawler Search 的命令行参数、输入格式和输出产物说明。
---

# Crawler Search 用法

## 最小调用

```bash
node ~/.openclaw/skills/crawler-search/run_pipeline.mjs \
  --question "问题" \
  --queries '[{"query":"关键词","researchGoal":"目标"},{"query":"https://mp.weixin.qq.com/..."}]' \
  --mode standard \
  --max-results 6 \
  --out-prefix /tmp/crawler_run

# 使用 Grok 作为显式增强搜索源
node ~/.openclaw/skills/crawler-search/run_pipeline.mjs \
  --question "研究 OpenClaw 最新版本变化" \
  --queries '[{"query":"用Grok搜索 OpenClaw latest release","researchGoal":"找版本变化"}]' \
  --mode standard \
  --prefer-grok true \
  --out-prefix /tmp/crawler_grok_release
```

## 参数

- `--question`：研究主问题，必填
- `--queries`：JSON 数组，必填；每项至少包含 `query`
- `--engine`：搜索引擎选择，默认 `auto`
- `--mode`：`quick | standard | deep`（`quick` 会对 Grok 类昂贵/实时源启用更轻量的参数，并优先利用短期缓存）
- `--max-results`：单源最大结果数，默认 `6`
- `--max-learnings`：提炼阶段最大 learnings 数，默认 `16`
- `--prefer-exa`：是否优先走 Exa
- `--prefer-grok`：是否优先走 Grok（仅文本查询；URL 仍按域名来源走）
- `--out-prefix`：输出文件前缀；不传时自动生成 `/tmp/crawler_search_<timestamp>`

## `queries` 输入格式

```json
[
  {
    "query": "OpenClaw skill graph validator",
    "researchGoal": "找修复方法"
  },
  {
    "query": "https://mp.weixin.qq.com/s/...",
    "researchGoal": "提取文章并纳入研究"
  }
]
```

说明：
- `query` 可以是自然语言，也可以是 URL
- URL 会先走 `source_router.mjs` 做来源识别
- 非 URL 默认走 `search`，开启 `--prefer-exa true` 时优先走 `exa`
- 开启 `--prefer-grok true` 或 `--engine grok` 时，文本查询优先走 `grok`；若 Grok 失败，自动回退 `search`
- Grok 更适合实时线索发现，不直接替代权威原文或最终证据

## 输出产物

- `<prefix>.search.json`：各 adapter 的采集结果
- `<prefix>.extract.json`：提炼后的 learnings / reflection
- `<prefix>.report.md`：渲染后的研究报告
- `<prefix>.final.json`：汇总摘要 + 路径索引

## 运行特性

- `collect.mjs` 先落盘原始搜索结果，再交给 deep-research 提炼
- 提炼阶段复用 `deep-research/extract_learnings.mjs`
- 报告阶段复用 `deep-research/render_report.mjs`
- 任一来源异常不会阻断整次运行；错误进入 `errors`
- 结果中会保留基础运行指标，如 `source`、`fallbackLevel`、`metrics.adapters[*].latencyMs/errorType/cacheHit`，用于后续评估搜索可得性
- `stats.runtime` 会聚合汇总指标：`outcomeBreakdown`、`cache`、`fallback`、`adapterRuns`、`avgAdapterLatencyMs`、`adapterBreakdown`、`errorTypes`
- `quick + prefer-grok` 场景下，Grok 结果会写入文件缓存；重复同题查询可直接命中缓存
- 若 Grok 首发失败但本地已有旧缓存，adapter 会优先返回 stale cache，并在 `metadata.cache.stale=true` / `fallbackOnError=true` 中显式标注
