---
description: Crawler Search 当前适配器列表、降级策略与统一输出约束。
---

# Crawler Search 适配器

## 当前适配器

- `search`：复用 `deep-research/search.mjs`
- `grok`：调用 `grok-search/scripts/grok_search.mjs`，适合实时 web / X 线索搜索；失败时显式降级到 `search`
- `wechat`：复用 `wechat-reader`
- `web`：三层智能降级
  1. `markdown.new/`：最快，适合 Cloudflare 保护站点
  2. `Scrapling`：浏览器指纹伪装、验证码处理更强
  3. `Jina Reader`：稳定备用
- `scrapling`：直接走 Scrapling，适合重度抓取场景
- `rss`：提取 RSS / Atom 内容
- `video`：提取 `yt-dlp` 元数据与字幕信息
- `github`：读取 GitHub REST 公开信息
- `exa`：Exa 语义搜索（需 `EXA_API_KEY`）
- `twitter`：预留接口，未配置时自动降级
- `xiaohongshu`：预留接口，未配置时自动降级

## 统一输出字段

所有 adapter 都应返回以下字段：

- `title`
- `url`
- `snippet`
- `content`
- `source`
- `score`
- `fetchedAt`
- `metadata`

## 路由与降级规则

- 输入是 URL：按域名判断来源（URL 不走 Grok adapter）
- 输入是自然语言：按关键词识别来源，默认回退到 `search`
- 开启 `preferExa`：普通搜索优先走 `exa`
- 开启 `preferGrok` 或 `engine=grok`：文本查询优先走 `grok`
- Grok 失败：显式回退到 `search`
- 某个 adapter 不可用：只记录错误，继续其他来源
- 预留型 adapter（如 `twitter` / `xiaohongshu`）未接通时自动降级，不影响整批任务

## 扩展原则

- 新来源优先做成独立 adapter，而不是把逻辑塞进 `collect.mjs`
- 任何新 adapter 都必须遵守统一输出结构
- 路由规则只放在 `source_router.mjs`
- 研究、提炼、报告逻辑继续留在 `deep-research`
- 实时/昂贵源后续应支持 quick mode、cache 与 cost/latency 指标
- 当前 `grok` adapter 已支持：`quick` 模式下的 1 小时缓存（相同 query + mode + maxResults 命中），并在 `metadata.cache` 与 `metrics.adapters[*].cacheHit` 中暴露命中状态
