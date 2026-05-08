---
title: "Retrieval Strategy (how agents should recall)"
description: "[已润色] Retrieval Strategy (how agents should recall) 的详细参考文档"
---

## Retrieval Strategy (how agents should recall)

## Retrieval Strategy (how agents should recall)

1. Use `memory_search` (max ~6 results)
2. Pick the best 1–2 hits
3. Use `memory_get` with line ranges
4. Inject the minimum text required

This keeps context small and precise.

---
