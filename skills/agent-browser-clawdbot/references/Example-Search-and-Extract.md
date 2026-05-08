---
title: "Example: Search and Extract"
description: "agent-browser 搜索提取实例：打开 Google → 快照获取搜索框 ref → 填充并回车 → 等待加载 → 快照获取结果 refs → 提取文本/链接"
---

## Example: Search and Extract

## Example: Search and Extract

```bash
agent-browser open https://www.google.com
agent-browser snapshot -i --json
# AI identifies search box @e1
agent-browser fill @e1 "AI agents"
agent-browser press Enter
agent-browser wait --load networkidle
agent-browser snapshot -i --json
# AI identifies result refs
agent-browser get text @e3 --json
agent-browser get attr @e4 "href" --json
```
