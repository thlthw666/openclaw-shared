---
description: "Bocha OpenAPI 关键字段速查：鉴权、端点、请求参数、响应结构与排错。"
---

# Bocha OpenAPI 速查（Deep Research）

> 来源：Bocha OpenAPI 文档（https://open.bochaai.com/openapi）与官方示例页。

## 前提（安装/配置）

1. 不需要额外安装 SDK，`search.mjs` 直接用 HTTP 调用。
2. 需要可用的 API Key：环境变量 `BOCHA_API_KEY`。
3. 默认端点：`https://api.bochaai.com/v1/web-search`。
4. 可选覆盖：`BOCHA_BASE_URL`（例如私有网关地址）。
5. 可选时效过滤：`BOCHA_FRESHNESS`（默认 `noLimit`）。

## 鉴权方式

- Header: `Authorization: Bearer <BOCHA_API_KEY>`
- Header: `Content-Type: application/json`

## 请求体（核心字段）

```json
{
  "query": "OpenClaw 最新版本",
  "summary": true,
  "count": 5,
  "page": 1,
  "freshness": "noLimit"
}
```

字段说明：
- `query`：检索关键词
- `summary`：是否返回摘要
- `count`：期望返回条数
- `page`：分页页号
- `freshness`：时间窗口（示例见文档；常用 `noLimit`）

## 响应结构（提取路径）

优先读取：
- `data.webPages.value`（数组）

每个结果常见字段：
- `name`/`title`
- `url`
- `summary`/`snippet`

## 快速验活

```bash
curl -s -X POST "https://api.bochaai.com/v1/web-search" \
  -H "Authorization: Bearer $BOCHA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query":"OpenClaw","summary":true,"count":3,"page":1,"freshness":"noLimit"}'
```

## 常见错误

- `401/403`：Key 无效或权限不足
- `429`：请求过频，需要限流/退避
- `5xx`：上游波动，建议短重试 + 引擎回退
