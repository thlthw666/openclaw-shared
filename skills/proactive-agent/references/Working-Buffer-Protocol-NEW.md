---
title: "Working Buffer Protocol ⭐ NEW"
description: "聚焦《Working Buffer Protocol ⭐ NEW》的核心概念、适用场景与执行步骤。"
---

## Working Buffer Protocol ⭐ NEW

## Working Buffer Protocol ⭐ NEW

**Purpose:** Capture EVERY exchange in the danger zone between memory flush and compaction.

### How It Works

1. **At 60% context** (check via `session_status`): CLEAR the old buffer, start fresh
2. **Every message after 60%**: Append both human's message AND your response summary
3. **After compaction**: Read the buffer FIRST, extract important context
4. **Leave buffer as-is** until next 60% threshold

### Buffer Format

```markdown
# Working Buffer (Danger Zone Log)
**Status:** ACTIVE
**Started:** [timestamp]

---
