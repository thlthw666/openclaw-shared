---
title: "Best Practices"
description: "agent-browser 最佳实践：总是用 -i --json、等待页面稳定、保存登录状态、使用 session 隔离上下文、调试时用 --headed"
---

## Best Practices

## Best Practices

1. **Always use `-i` flag** - Focus on interactive elements
2. **Always use `--json`** - Easier to parse
3. **Wait for stability** - `agent-browser wait --load networkidle`
4. **Save auth state** - Skip login flows with `state save/load`
5. **Use sessions** - Isolate different browser contexts
6. **Use `--headed` for debugging** - See what's happening
