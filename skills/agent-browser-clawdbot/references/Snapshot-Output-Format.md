---
title: "Snapshot Output Format"
description: "agent-browser snapshot 输出格式：JSON 结构包含 accessibility tree 快照和 refs 字典（每个 ref 包含 role/name，用于后续交互）"
---

## Snapshot Output Format

## Snapshot Output Format

```json
{
  "success": true,
  "data": {
    "snapshot": "...",
    "refs": {
      "e1": {"role": "heading", "name": "Example Domain"},
      "e2": {"role": "button", "name": "Submit"},
      "e3": {"role": "textbox", "name": "Email"}
    }
  }
}
```
