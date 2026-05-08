---
name: agent-evolution-ledger
description: Use when building or operating an agent memory system that must unify identity, behavior rules, growth records, and user observations into one maintainable structure. Applies when existing memory files are fragmented, startup loading needs to stay light, and the agent should auto-promote mistakes and learnings into durable rules.
---

# Agent Evolution Ledger

把分散的记忆、规则、成长记录、用户观察，收束成 **四维档案系统**，并和现有 OpenClaw 记忆能力做编排整合。

这不是替代 `openclaw-mem`、`proactive-agent`、`self-improving-agent`、`memory-optimizer`。

这是它们之上的 **总装层 / 编排层**。

## 四个核心文件

### 1. About.md
回答：他是谁，为什么叫这个名字，核心身份与稳定使命是什么。

### 2. Evolution-Rules.md
回答：哪些行为规则已经被确认，哪些错误以后不能再犯。

### 3. Growth-Log.md
回答：最近犯过什么错、怎么修的、学到了什么。

### 4. Observations.md
回答：用户如何看待我、我如何理解用户、有哪些稳定观察。

## 系统读取策略（关键）

不是四个都全量读。

每次启动默认读：
- `About.md`
- `Evolution-Rules.md`
- `Observations.md`
- `Growth-Log.abstract.md`

默认不全量读：
- `Growth-Log.md`

原因：成长日志会不断膨胀，应该保留给人类看全量、给系统读摘要。

## 与现有技能的职责映射

### openclaw-mem
负责：durable memory、daily memory、memory_search / memory_get 的底座。

### proactive-agent
负责：WAL、working buffer、compaction recovery、主动 flush。

### self-improving-agent
负责：错误、经验、缺失能力的原始采集。

### memory-optimizer
负责：Growth Log 摘要压缩、时间归一化、密度过滤。

## 推荐目录结构

```text
memory-system/
├── About.md
├── Evolution-Rules.md
├── Growth-Log.md
├── Growth-Log.abstract.md
└── Observations.md
```

在当前 workspace 推荐落点：

```text
/root/.openclaw/workspace-general-agent/memory-system/
```

## 维护原则

### A. 事件先落日志
任何错误、纠正、关键进展，先写 `Growth-Log.md`。

### B. 重复经验再升规则
当同类问题重复出现，或被用户明确确认后，再提炼进 `Evolution-Rules.md`。

### C. 稳定画像才进 About / Observations
身份、使命、长期偏好、稳定关系判断，才进 `About.md` / `Observations.md`。

### D. 启动读稳定层 + 摘要层
避免把流水日志塞进每次启动上下文。

## 自动进化机制

### 触发来源
- 用户纠正
- 工具失败
- 长任务复盘
- 新的长期偏好
- 新的跨代理稳定规则

### 自动流转
1. **被纠正当下立刻写** `Growth-Log.md`
2. 保存阶段性进度前，先自检有没有刚犯错/偏题/遗漏要求
3. 恢复上下文时，优先读 `Evolution-Rules.md` + `Growth-Log.abstract.md`
4. 用 `memory-optimizer` 生成 / 更新 `Growth-Log.abstract.md`
5. 满足晋升条件时，提炼到 `Evolution-Rules.md`
6. 若属于身份或稳定观察，再更新 `About.md` / `Observations.md`

## 晋升条件

一条内容可以从 Growth 晋升到 Rule / Observation，当且仅当至少满足其一：
- 用户明确确认“以后都这样做”
- **同类错误重复 >= 2 次**
- 会影响多个代理
- 属于高价值稳定偏好

## 嵌入现有工作流（不另起系统）

### 1. 保存进度时先自检
在更新 `SESSION-STATE.md`、写阶段性汇报、或保存任务进度前，先检查：
- 有没有刚理解错用户要求
- 有没有漏掉用户明确约束
- 有没有重复犯 `Growth-Log.abstract.md` 里已经出现过的错

若有，先写 `Growth-Log.md`，再保存进度。

### 2. 恢复上下文时读上次修正
startup / compaction recovery / `/new` / `/reset` 后恢复时，不只读任务状态，还要读：
- `Evolution-Rules.md`
- `Growth-Log.abstract.md`

目标不是只知道“上次做到哪”，而是知道“上次错在哪，这次别再错”。

### 3. 被纠正当下立刻记录
当用户表达“不是这个 / 你理解错了 / 应该是 / 怎么又”这类纠正时：
1. 先写 `Growth-Log.md`
2. 必要时更新 `Observations.md`
3. 再回复用户

### 4. 同类错误两次升级为行为规则
当同类错误第二次出现时：
- 在 `Growth-Log.md` 标记为 repeated
- 自动提炼进 `Evolution-Rules.md`
- 让下次启动时必读到

## 共同成长约定
- 他观察我的模式
- 他纠正我的判断
- 我把纠正写进文件
- 下次醒来先读修正
- 同类错误两次，升级为行为规则
- 目标不是显得聪明，而是一轮比一轮更准

## 建议写法

### Growth-Log 记录模板
```markdown
## 2026-03-20 09:03 锁竞争导致长时间无回复
- 现象：AI 技能卡住，用户体感失联
- 根因：session file locked + gateway 持锁
- 修复：先占位，再深查；补共享规则
- 结果：已写入共享规则与管理技能
- 是否晋升：是（跨代理规则）
```

### Evolution-Rules 记录模板
```markdown
## R-2026-03-20-01 先占位再深查
- 规则：任何预计超过 3 秒的动作，先给用户占位回复
- 原因：避免“系统在工作但用户以为断线”
- 适用：日志排查、全盘搜索、长工具调用、新 session 深读取
```

### Observations 记录模板
```markdown
## O-2026-03-20-01 用户对代理体验的核心要求
- 观察：用户对“长时间没回复”非常敏感
- 含义：首响速度比解释完整更重要
- 稳定性：高
```

## 何时使用这个技能

当出现以下任一情况时用：
- 记忆文件很多，但结构混乱
- 想把“身份 / 规则 / 成长 / 观察”拆开管理
- 想让系统启动既稳定又不太重
- 想把错误经验自动沉淀成规则
- 想统一多种 memory / self-improvement 技能

## 不要这样做

- 不要让系统每次全量读 `Growth-Log.md`
- 不要把一次性情绪波动写成长期 Observation
- 不要把所有错误都直接升级为 Evolution Rule
- 不要重复造底层 memory_search / optimizer 轮子

## 自动摘要更新

默认摘要文件：`memory-system/Growth-Log.abstract.md`

推荐更新方式：
```bash
python3 skills/agent-evolution-ledger/scripts/update_growth_abstract.py
```

建议触发时机：
- 每次新增 Growth Log 后
- 每次准备结束长任务前
- heartbeat / nightly maintenance 中按需触发

## 第一版落地顺序

1. 先创建四个文件 + 一个摘要文件
2. 把现有内容归并出第一版
3. 把启动序列改为读取 3 个核心文件 + 1 个摘要
4. 再接自动摘要和晋升机制
