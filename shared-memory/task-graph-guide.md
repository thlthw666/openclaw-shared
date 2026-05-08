# Task Graph 使用指南

## 文件路径
`/root/.openclaw/shared-memory/task-graph.json`

## 用途
记录6个代理当前所有进行中任务的全局状态，消除每次会话重复交代背景的摩擦。

---

## 如何读取

**每次Session启动时**（已写入各代理 AGENTS.md 启动序列）：
```bash
cat /root/.openclaw/shared-memory/task-graph.json
```

**收到模糊指令时**（如"继续"、"推进"、"上次做到哪了"）：
- 以 task-graph 为优先参考，找到自己 owner 的任务，从 `phase` 字段恢复上下文。

---

## 如何更新

**触发时机**（任意一条满足即更新）：
1. 任务启动 — 新建条目，填写所有字段
2. 阶段变更 — 更新 `phase`（具体到"下一步是什么"）
3. 任务完成 — 从 `active_tasks` 移除，或标记为 archived
4. 优先级/截止日期变化 — 更新对应字段

**最小更新动作**：
```bash
# 用 Python 或直接编辑 JSON
# 必须更新的字段：phase + last_updated
```

**更新原则**：
- 只负责自己 `owner` 的任务条目
- `phase` 字段必须具体到"下一步是什么"，不写模糊描述
- `context_hint` 是给其他代理看的一句话背景，保持简洁

---

## 字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 唯一标识，kebab-case | `trading-indicator-dev` |
| `title` | 任务标题 | `交易指标开发（缠论MACD完善）` |
| `owner` | 负责代理名称 | `stock-analyst-agent` 或 `all` |
| `phase` | 当前阶段+下一步 | `已完成X，下一步：做Y` |
| `priority` | `high` / `medium` / `low` | `high` |
| `deadline` | ISO日期或 `null` | `2026-04-07` |
| `last_updated` | 最后更新日期 | `2026-03-30` |
| `context_hint` | 一句话背景 | `操作手册路径/关键参数` |

---

## 各代理前缀（Dinox共享知识库）

| 代理 | 前缀 |
|------|------|
| general-agent | GE |
| stock-analyst-agent | SA |
| writer-agent | WR |
| cognitive-agent | CO |
| trend-agent | TR |
| tech-explorer-agent | TE |
