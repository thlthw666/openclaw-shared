---
title: "Pre-Compaction Flush (why this exists)"
description: "在系统强制压缩上下文前，主动同步重要数据的机制。"
---

## Pre-Compaction Flush (why this exists)

## Pre-Compaction Flush (why this exists)

Before OpenClaw compacts the session, it triggers a **silent reminder**.

This skill uses that moment as a **Save Game checkpoint**.

### What happens:
1. Durable knowledge is extracted
2. Daily notes are written to today’s log
3. Durable items are promoted to `MEMORY.md`
4. Agent replies `NO_REPLY` (user never sees this)

This prevents knowledge loss without interrupting you.

---
