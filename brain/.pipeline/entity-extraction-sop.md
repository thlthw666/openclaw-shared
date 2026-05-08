# Entity Extraction Pipeline（实体提取管道）

> 每日对话 → 实体检测 → 实体页面更新 → 档案复合。这是从 GBrain 思想到 OpenClaw 落地的核心工作流。

## State
- **类型:** 操作 SOP / Enrichment 管道
- **来源:** GBrain Skillpack - entity-detection.md + brain-agent-loop.md
- **状态:** 概念验证完成，2026-04-13 创建了第一版档案

## 完整工作流

```
Step 1: 信号触发（每次对话结束）
  → 检查对话中是否涉及：
    (a) 新的人名/公司名
    (b) 对已知实体的更新
    (c) 原创想法/洞察

Step 2: 实体检测（Entity Detection）
  → 对每条新实体：
    - 用 gbrain search 查是否已有页面
    - 有 → 追加 Timeline 条目 + 检查是否需要更新 Compiled Truth
    - 无 → 评估重要性，重要则创建新页面

Step 3: 写入 Brain
  → 更新 brain/{type}/{slug}.md
  → 格式：Compiled Truth（上方）+ Timeline（下方）
  → 追加反向链接到相关实体页面

Step 4: 同步
  → 更新 brain index（供后续查询使用）

Step 5: Dream Cycle（可选，每日执行）
  → Phase 1: 扫描当天所有对话，检测新人/碎片
  → Phase 2: 修复断裂引用
  → Phase 3: 从新 Timeline 条目重新生成 Compiled Truth
```

## 当前 OpenClaw 适配
- 存储位置: `/root/.openclaw/brain/`
- 子目录: `people/` / `companies/` / `concepts/` / `projects/` / `originals/`
- 格式: 纯 Markdown，Compiled Truth + Timeline
- 检索: 暂无向量检索（轻量先跑通 keyword search）

## 当前缺口
1. **自动触发**：没有在每次对话结束时自动触发 Step 1-2
2. **反向链接**：目前页面没有强制加反向链接
3. **Dream Cycle**：尚未接入 OpenClaw 梦境系统
4. **向量检索**：目前纯 keyword search，无 hybrid search

## See Also
- [[entity-detection]]
- [[dream-cycle]]
- [[compiled-truth-timeline]]

---

## Timeline
- **2026-04-13** | tech-explorer-agent 创建本 SOP 初稿，概念验证完成 [来源: 本次对话]
