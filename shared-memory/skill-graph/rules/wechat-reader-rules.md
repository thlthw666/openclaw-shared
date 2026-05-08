---
title: 微信文章读取规则
description: 读取微信文章的完整技能链，包括 Node.js 主版本和 Python Fallback
tags: [wechat, article, reader, skill-chain]
agent: [general-agent, trend-agent, stock-agent, paper-agent, invest-agent, travel-agent]
---

# 微信文章读取规则

## 核心规则

当遇到微信文章 URL (`mp.weixin.qq.com`) 时，必须按以下顺序执行：

### 技能链执行顺序

1. **Node.js 主版本**（首选）
   ```bash
   node ~/.openclaw/skills/wechat-reader/main.js read "<URL>"
   ```

2. **Python Fallback**（主版本失败时）
   ```bash
   python3 ~/.openclaw/skills/wechat-reader/wechat_article_reader.py "<URL>"
   ```

3. **统一入口**（推荐）
   ```bash
   bash ~/.openclaw/skills/wechat-reader/wechat-read.sh "<URL>"
   ```

4. **兜底**（两者都失败时）
   - 请求用户提供文章内容
   - 记录到 [[error-patterns]]

## 状态追踪

每次执行后自动记录到：
- `~/.openclaw/skills/wechat-reader/status.md`

## 备选方案：Agent-Reach

当技能链失败时，可使用 Agent-Reach：

1. **搜索**（推荐）：
```python
python3 -c "
import asyncio
from miku_ai import get_wexin_article
async def s():
    for a in await get_wexin_article('关键词', 5):
        print(f'{a[\"title\"]} | {a[\"url\"]}')
asyncio.run(s())
"
```

2. **读取**（需 Camoufox）：
```bash
cd ~/.agent-reach/tools/wechat-article-for-ai && python3 main.py "<URL>"
```

## 相关链接

- 属于：[[asset-priority-rules|资产优先级规则体系]]
- 技能：[[skill-governor|skill-governor]]（复杂任务时使用）
- 技能：[[agent-reach|Agent-Reach]]（互联网能力）
- 错误模式：[[error-patterns|常见错误]]

## 失败模式

| 模式 | 原因 | 解决方案 |
|------|------|---------|
| 验证码拦截 | 频繁访问/IP标记 | 切换 Python Fallback |
| 网络超时 | 不稳定 | 重试3次后切换 |
| 内容为空 | 解析失败 | 请求用户提供 |

---

*本规则属于 [[evolution-rules|演化规则体系]]*
