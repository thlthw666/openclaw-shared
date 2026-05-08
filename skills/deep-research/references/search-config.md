---
description: "搜索引擎配置和故障排查，搜索出问题时必读"
---

# 搜索引擎配置和故障排查

## SearXNG 配置

| 项目 | 值 |
|------|-----|
| 端点 | http://127.0.0.1:18080 |
| Docker 容器名 | searxng |
| 搜索格式 | `http://127.0.0.1:18080/search?q={query}&format=json` |

### 常用操作

```bash
# 检查服务状态
docker ps | grep searxng

# 重启服务
docker restart searxng

# 快速测试
curl -s "http://127.0.0.1:18080/search?q=test&format=json" | head -c 200

# 查看日志
docker logs searxng --tail 50
```

## Grok 配置（第一优先级）

| 项目 | 值 |
|------|-----|
| API Key | 优先 `openclaw.json` 的 `zhizengzeng.apiKey`，其次 `qiniu.apiKey`，都缺失时使用 `GROK_API_KEY` |
| 端点 | 优先 `openclaw.json` 的 `zhizengzeng.baseUrl/chat/completions`，其次 `qiniu.baseUrl/chat/completions`；可用 `GROK_BASE_URL` 覆盖 |
| 默认模型 | `grok-4.1-fast`（可用 `GROK_MODEL` 覆盖；旧模型 `grok-4-1-fast-non-reasoning` 作为后备） |
| 鉴权 | `Authorization: Bearer <provider.apiKey 或 GROK_API_KEY>` |
| 搜索模式 | `search_parameters: {mode: "on", sources: [{type: "web"}]}` |

> Grok 是 LLM 驱动的搜索引擎，通过 OpenAI 兼容 API 的 `search_parameters` 实现实时联网搜索。
> 返回结果要求 JSON 结构化格式（title/url/snippet），解析失败时自动从内容中提取 URL 构建合成结果。
> 若默认模型不可用，脚本会自动回退到旧模型 `grok-4-1-fast-non-reasoning`，避免搜索流程中断。

### 快速测试

```bash
curl -s "https://api.zhizengzeng.com/v1/chat/completions" \
  -H "Authorization: Bearer $GROK_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"grok-4.1-fast","messages":[{"role":"user","content":"test"}],"search_parameters":{"mode":"on","sources":[{"type":"web"}]},"stream":false,"max_tokens":200}' \
  | head -c 400
```

## Bocha 配置

| 项目 | 值 |
|------|-----|
| API Key | 环境变量 `BOCHA_API_KEY` |
| 端点 | `https://api.bochaai.com/v1/web-search`（可用 `BOCHA_BASE_URL` 覆盖） |
| 鉴权 | `Authorization: Bearer <BOCHA_API_KEY>` |
| 关键参数 | `query`、`summary`、`count`、`page`、`freshness` |
| 文档 | https://open.bochaai.com/openapi |

> 文档要点：响应正文通常在 `data.webPages.value`，每项含 `name/title`、`url`、`summary/snippet`。

### 快速测试

```bash
curl -s -X POST "https://api.bochaai.com/v1/web-search" \
  -H "Authorization: Bearer $BOCHA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query":"OpenClaw 最新版本","summary":true,"count":3,"page":1,"freshness":"noLimit"}' \
  | head -c 400
```

## Tavily 配置

| 项目 | 值 |
|------|-----|
| API Key | 环境变量 `TAVILY_API_KEY` |
| 端点 | https://api.tavily.com/search |
| 文档 | https://docs.tavily.com |

### 快速测试

```bash
curl -s -X POST "https://api.tavily.com/search" \
  -H "Content-Type: application/json" \
  -d "{\"api_key\":\"$TAVILY_API_KEY\",\"query\":\"test\",\"max_results\":1}" \
  | head -c 200
```

## 引擎选择策略（auto 模式）

```
0. 尝试 Grok（当可解析到 `zhizengzeng/qiniu` provider 或已配置 `GROK_API_KEY`）
   ├─ 成功且质量达标 → 使用 Grok 结果
   ├─ 成功但低相关/空结果 → 回退到 Bocha
   └─ 失败（鉴权/超时/连接错误）→ 回退到 Bocha
1. 尝试 Bocha（当 `BOCHA_API_KEY` 已配置）
   ├─ 成功且质量达标 → 使用 Bocha 结果
   ├─ 成功但低相关/空结果 → 回退到 SearXNG
   └─ 失败（鉴权/超时/连接错误）→ 回退到 SearXNG
2. 尝试 SearXNG
   ├─ 成功且质量达标 → 使用 SearXNG 结果
   ├─ 成功但低相关/空结果 → 回退到 Tavily
   └─ 失败（超时/连接错误）→ 回退到 Tavily
3. 尝试 Tavily
   ├─ 成功 → 使用 Tavily（并可合并部分 SearXNG 结果）
   └─ 失败 → 进入兜底方案
4. 兜底：用 web_fetch 直接抓取搜索页面
```

## 常见问题排查

### SearXNG 返回空结果

原因：上游搜索引擎（Google/Bing/DuckDuckGo）封禁了 SearXNG 实例的 IP。

解决：
1. 检查 SearXNG 配置中启用了哪些引擎：`docker exec searxng cat /etc/searxng/settings.yml | grep -A2 engines`
2. 尝试切换引擎（如从 google 切到 duckduckgo）
3. 重启容器：`docker restart searxng`
4. 如果持续为空，直接使用 Tavily

### Bocha 返回 401/403

原因：`BOCHA_API_KEY` 无效、过期或没有开通对应能力。

解决：
1. 检查环境变量：`echo $BOCHA_API_KEY | head -c 10`
2. 确认 header 是否为 `Authorization: Bearer ...`
3. 到博查控制台核对 key 状态和调用权限

### Bocha 返回 429

原因：请求频率超限。

解决：
1. 控制并发、加重试退避（1-2 秒）
2. 使用 `--engine searxng` 或 `--engine tavily` 临时绕行

### Tavily 返回 401

原因：API Key 无效或过期。

解决：
1. 检查环境变量：`echo $TAVILY_API_KEY | head -c 10`
2. 确认 Key 未过期（登录 Tavily 控制台检查）
3. 检查是否超出配额

### Tavily 返回 429

原因：请求频率超限。

解决：
1. 等待 1-2 秒后重试
2. 减少并发查询数
3. 切换到 SearXNG

### 所有引擎都失败

兜底方案：
1. 用 `web_fetch` 直接抓取搜索引擎页面：
   ```
   web_fetch("https://www.google.com/search?q={query}", extractMode="text")
   ```
2. 从抓取的文本中手动提取信息
3. 如果连 web_fetch 也失败，告知用户搜索服务暂时不可用，建议稍后重试

### 搜索结果质量差

症状：返回的结果与查询不相关，或全是广告/垃圾内容。

解决：
1. 优化查询关键词（更具体、加限定词）
2. 添加 `-site:` 排除低质量站点
3. 尝试不同引擎（SearXNG 和 Tavily 的排序算法不同）
4. 对于中文查询，确保关键词是中文（不要用拼音）

## 中文专业领域搜索降级链（2026-02-21 实战验证）

> 以下经验来自尿素期现货深度研究实战，适用于中文大宗商品、金融、行业研究等专业领域。

### 降级优先级

| 优先级 | 方案 | 适用场景 | 限制 |
|--------|------|---------|------|
| 0 | search.mjs (Grok) | 中英文通用，LLM 驱动联网搜索 | 依赖 `zhizengzeng/qiniu` provider 或 `GROK_API_KEY`，响应较慢（10-20s） |
| 1 | search.mjs (Bocha) | 中文/中英混合研究主力 | 依赖 BOCHA_API_KEY，受配额限制 |
| 2 | 百度搜索页 web_fetch | Bocha 不可用时的中文兜底 | ~10次/session 后触发验证码 |
| 3 | search.mjs (SearXNG) | 英文查询或补充来源 | 中文大宗商品查询 relevance≈0 |
| 4 | search.mjs (Tavily) | 最后一个 API 搜索兜底 | 中文查询可能超时 |
| 5 | exec+curl 本地 SearXNG | web_fetch localhost 被屏蔽时 | Bing 后端中文质量差 |
| 6 | Bing/Sogou/Google/DDG | 最后手段 | 中文专业领域几乎不可用 |
| 7 | 直接 URL 抓取 | 仅静态页面 | 金融数据站点动态渲染，基本 404 |
| 8 | 浏览器自动化 | 终极手段 | 效率最低 |

### 百度搜索页 web_fetch 用法

```
web_fetch("https://www.baidu.com/s?wd=尿素供需基本面开工率库存2025", extractMode="markdown", maxChars=10000)
```

优势：百度搜索结果页的摘要本身包含大量结构化信息（日期、价格、百分比），不需要点进原文就能提取关键事实。

限制：
- 约 10 次搜索后触发 IP 级验证码，需控制节奏
- 验证码恢复时间不确定（可能需要数小时）
- 摘要信息有截断，深度不如原文

### 中文查询设计技巧

1. **关键词堆叠**：百度对长查询容忍度高，把多个关键概念塞进一条查询
   - ✅ `尿素供需基本面开工率库存2025`（一次覆盖多个子话题）
   - ❌ `尿素开工率`（太泛，返回科普内容）

2. **时间锚定**：每条查询带年份，确保时效性
   - ✅ `尿素期货价格走势2025年2月`
   - ❌ `尿素期货价格走势`（可能返回 2023 年旧数据）

3. **并行容错**：同时发出多个 web_fetch，部分 404/超时不影响整体

### 不可用的中文金融数据站点（web_fetch）

以下站点使用动态渲染（JS SPA），web_fetch 直接抓取返回 404 或空内容：
- 东方财富 (eastmoney.com) — 期货行情页、资讯页均 404
- 生意社 (100ppi.com) — 商品日价页 404
- 我的钢铁 (mysteel.com) — 化工频道 404
- 新浪财经 (finance.sina.com.cn) — 200 但内容乱码（编码问题）
- 金投网 (cngold.org) — 期货频道 404

如需这些站点数据，必须使用浏览器自动化。

### 搜索引擎耗尽后的应对

当所有搜索引擎都不可用时，切换到"纯分析模式"：
1. 基于已累积的 learnings 做交叉验证
2. 量化多空打分
3. 情景推演（乐观/中性/悲观）
4. 分角色策略建议
这一步不需要新数据，需要的是对已有数据的深度加工。
