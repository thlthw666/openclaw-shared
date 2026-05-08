---
title: "Example: Multi-Session Testing"
description: "agent-browser 多会话测试实例：同时运行 admin 和 user 两个隔离的浏览器会话，各自加载不同的登录状态，用于权限测试"
---

## Example: Multi-Session Testing

## Example: Multi-Session Testing

```bash
# Admin session
agent-browser --session admin open app.com
agent-browser --session admin state load admin-auth.json
agent-browser --session admin snapshot -i --json

# User session (simultaneous)
agent-browser --session user open app.com
agent-browser --session user state load user-auth.json
agent-browser --session user snapshot -i --json
```
