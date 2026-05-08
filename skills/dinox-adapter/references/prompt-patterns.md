---
description: Dinox 请求的提问模板与输出组织方式，帮助代理先粗查再细读并把结果说清楚。
---

# Dinox Prompt Patterns

## 1. 先粗查再细读

适用：用户只给主题，没有给 note id。

模式：
1. 先 `note search`
2. 再根据命中结果决定 `note preview` 或 `note detail`
3. 若要看关系，再进 `graph related`

标准命令链：
```bash
dino note search "<关键词>" --limit 5 --offset 0 --format json --offline
dino note preview <id> --lines 40 --format json --offline
```

输出模板：
- 我先粗查了关键词：`<关键词>`
- 命中 `<N>` 条，最相关的是：`<标题>`（`<id>`）
- 下一步可选：看预览 / 看全文 / 看关系图谱

## 2. 先看全局再查局部

适用：用户问“Dinox 现在怎么样”“图谱规模如何”。

标准命令链：
```bash
dino graph stats --format json --offline
dino meta stats --format json --offline
```

输出模板：
- 图谱规模：`notes=<n>`，`links=<n>`，`isolated=<n>`
- 元信息：`tags=<n>`，`boxes=<n>`
- 判断：当前更适合先做 `<搜索/清理孤点/关系挖掘>`

## 3. 写操作对象复述模板

适用：任何 write tier 动作。

先说清楚：
- 对象是谁
- 动作是什么
- 会影响几条记录

模板：
- “我将创建 1 条 Dinox 笔记《<标题>》。”
- “我将更新 note `<id>`，变更字段为：<字段列表>。”
- “我将删除（软删除）note `<id>`。”

## 4. 管理操作对象复述模板

适用：任何 admin tier 动作。

模板：
- “我将把 Dinox 配置 `<key>` 改为 `<value>`。”
- “我将把文件 `<path>` 上传到 `<storage target>`。”
- “我将重启 Dinox daemon / 更新 Dinox CLI。”

## 5. 结果整理模板

推荐结构：
1. 结论
2. 我执行了什么命令
3. 命中了什么
4. 下一步建议

示例：
- 结论：Dinox 里有 12 条 QMT 相关笔记，先看《实盘策略进化》。
- 已执行：`dino note search "QMT" --limit 3 --offset 0 --format json --offline`
- 命中：返回 3 条候选，第一条相关性最高
- 下一步：要不要我继续展开全文，或者直接看它的 related graph
