---
title: Agent-Reach
description: 给AI Agent一键装上互联网能力，支持30+平台包括微信公众号
tags: [agent, reach, internet, platform, wechat]
agent: [all]
---

# Agent-Reach

## 定位

给 AI Agent 一键装上互联网能力，支持 30+ 平台。

## 核心能力

| 平台 | 功能 | 状态 |
|------|------|------|
| 微信公众号 | 搜索+阅读 | ✅ miku_ai 搜索可用 |
| 全网搜索 | Exa语义搜索 | ✅ MCP可用 |
| Twitter/X | 搜索+读取 | ✅ 可用 |
| YouTube | 字幕提取 | ✅ yt-dlp可用 |
| Reddit | 搜索+读取 | ✅ curl可用 |

## 微信文章读取

### 搜索（已可用）
```bash
python3 -c "
import asyncio
from miku_ai import get_wexin_article
async def s():
    for a in await get_wexin_article('关键词', 5):
        print(f'{a[\"title\"]} | {a[\"url\"]}')
asyncio.run(s())
"
```

### 读取（需要 Camoufox）
```bash
cd ~/.agent-reach/tools/wechat-article-for-ai && python3 main.py "<URL>"
```
⚠️ 需要下载 Camoufox 浏览器（713MB，首次下载慢）

## 相关工具

- [[wechat-reader-rules|微信文章规则]] - 现有技能链
- [[skill-governor|skill-governor]] - 任务分解

---

*Agent-Reach 技能路径：~/.openclaw/skills/agent-reach/SKILL.md*
