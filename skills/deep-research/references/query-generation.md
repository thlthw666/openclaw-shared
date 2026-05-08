---
description: "问题拆解和搜索查询生成的指令，包含 researchGoal 设计、查询扩展策略和示例。"
---

# 查询生成指令

## 基础查询生成

### 原则
1. 优先生成少量精准查询（简单问题 1 条就够，不要过度拆分）
2. 每条查询聚焦一个具体方面
3. 每条查询附带 researchGoal（为什么搜 + 拿到结果后怎么推进）
4. 注入时效性（加入年份、「最新」、「2025」等）
5. 查询之间不要重复（不同角度，不同关键词）

### researchGoal 设计

researchGoal 不是查询的重复，而是说明：
- 这条查询要解决什么子问题
- 拿到结果后如何推进整体研究
- 需要特别关注结果中的什么信息

示例：
```json
{
  "query": "商汤科技 2025 年报 营收",
  "researchGoal": "获取商汤最新财务数据（营收、利润、业务线占比），作为后续竞品对比的基准"
}
```

### 输出格式

```json
[
  {"query": "查询1", "researchGoal": "目标1"},
  {"query": "查询2", "researchGoal": "目标2"}
]
```

## 查询扩展（deep 模式专用）

在 deep 模式下，对基础查询做扩展以提高覆盖面：

### 同义词扩展
- 「人工智能」→ 「AI」「机器学习」「深度学习」
- 「竞争对手」→ 「竞品」「同行」「对标公司」
- 「营收」→ 「收入」「revenue」「财报」

### 平台定向（site: 前缀）
中文研究常用平台：
- `site:zhihu.com` — 深度讨论和专业分析
- `site:36kr.com` — 科技行业新闻
- `site:xueqiu.com` — 投资分析和财务数据
- `site:mp.weixin.qq.com` — 公众号深度文章

英文研究常用平台：
- `site:reuters.com` — 权威新闻
- `site:techcrunch.com` — 科技行业
- `site:arxiv.org` — 学术论文

### 多语言扩展
中文主题也生成 1-2 条英文查询（覆盖国际视角）：
- 「商汤科技竞品」→ 额外生成 "SenseTime competitors market cap 2025"

## 示例

### 简单问题（quick 模式，1 条查询）
用户：「OpenAI 最新一轮融资多少钱？」
```json
[{"query": "OpenAI 2025 最新融资金额", "researchGoal": "获取 OpenAI 最近一轮融资的具体金额、估值和投资方"}]
```

### 对比分析（standard 模式，3 条查询）
用户：「帮我对比商汤科技和云从科技」
```json
[
  {"query": "商汤科技 2025 年报 营收 利润", "researchGoal": "获取商汤最新财务数据作为对比基准"},
  {"query": "云从科技 2025 财报 营收 市值", "researchGoal": "获取云从最新财务数据，与商汤对比"},
  {"query": "商汤 云从 业务对比 AI视觉 智慧城市", "researchGoal": "了解两者业务重叠度和差异化"}
]
```

### 全面调研（deep 模式，5 条查询）
用户：「深度研究 2025 年中国 AI 大模型行业格局」
```json
[
  {"query": "2025 中国AI大模型 市场格局 排名", "researchGoal": "了解整体行业格局和主要玩家"},
  {"query": "百度文心 阿里通义 字节豆包 2025 对比", "researchGoal": "对比头部厂商的产品和技术路线"},
  {"query": "中国AI大模型 开源 DeepSeek Qwen 2025", "researchGoal": "了解开源生态和技术趋势"},
  {"query": "AI大模型 商业化 落地场景 2025 中国", "researchGoal": "了解商业化进展和主要应用场景"},
  {"query": "China AI LLM market 2025 landscape", "researchGoal": "获取国际视角的分析和评价"}
]
```
