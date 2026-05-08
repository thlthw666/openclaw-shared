---
title: "Memory Architecture"
description: "聚焦《Memory Architecture》的核心概念、适用场景与执行步骤。"
---

## Memory Architecture

## Memory Architecture

**Problem:** Agents wake up fresh each session. Without continuity, you can't build on past work.

**Solution:** Three-tier memory system.

| File | Purpose | Update Frequency |
|------|---------|------------------|
| `SESSION-STATE.md` | Active working memory (current task) | Every message with critical details |
| `memory/YYYY-MM-DD.md` | Daily raw logs | During session |
| `MEMORY.md` | Curated long-term wisdom | Periodically distill from daily logs |

**Memory Search:** Use semantic search (memory_search) before answering questions about prior work. Don't guess — search.

**The Rule:** If it's important enough to remember, write it down NOW — not later.

---
