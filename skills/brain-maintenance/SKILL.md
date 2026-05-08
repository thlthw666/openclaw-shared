---
description: Brain 持久记忆层维护工具集——ingest、lint、query 三个核心操作的标准化入口。维护 /root/.openclaw/brain/
  的健康度与编译纪律，是跨 agent 知识共享的基础设施。
metadata:
  openclaw:
    version: 1.0.0
name: brain-maintenance
---


# Brain Maintenance — 持久记忆层维护工具


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 三个核心操作

### 1. ingest — 标准化材料归档

```bash
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_ingest.py \
  --url "https://..." --title "文章标题" --category media

python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_ingest.py \
  --file /path/to/doc.md --title "文档标题" --category originals

python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_ingest.py \
  --note "内联笔记" --title "标题" --category originals
```

**流程：** 原始材料 → originals/归档 → 实体文件更新（Compiled Truth + Timeline）→ log.md记录

**禁止：** 跳过 originals 直接改实体文件

---

### 2. lint — 健康检查

```bash
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_lint.py
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_lint.py --fix
```

**检查项：**
- 孤儿页（无反向链接）
- 矛盾（State/Timeline 异常）
- 过期（60天以上无更新）
- 空洞（Compiled Truth 为空）
- 断链（指向不存在的文件）

---

### 3. query — 标准化查询

```bash
# 按名称查询实体
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_query.py "汤安"

# 全量索引
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_query.py --all

# 最近 7 天更新
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_query.py --recent 7

#只看 concepts
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_query.py --concepts
```

---

## 与 skill-evolution-manager 的关系

brain-maintenance 管理 **brain 层**的进化，skill-evolution-manager 管理 **skill 层**的进化。两者分工明确，互补整合。

**进化回流管道：**
```
skill-evolution-manager 确认 pattern
  → 写入 brain/concepts/
  → 跨 agent 共享
  → 所有 agent 受益
```

**统一评分入口：**
```bash
# 达尔文进化综合评分（skill + brain 两层）
python3 scripts/darwin_score.py --verbose

# 单独看 skill 进化
python3 scripts/darwin_score.py --skill-only

# 单独看 brain 进化
python3 scripts/darwin_score.py --brain-only
```

---

## 核心规范

### Brain SCHEMA 核心规则

每个实体文件（people/companies/projects/*）必须包含：
- `## State` — 当前快照
- `## What They Are Like`（Compiled Truth）— 综合判断（不是流水账）
- `## Timeline` — 只追加，不修改历史行

### 跨 agent 共享规则

- Brain 在 `/root/.openclaw/brain/`，所有 agent 共享
- 写入时在 Timeline 标注 agent 名称
- 同一实体以"最后写入者+主负责 agent"判断为准
- 主负责 agent 负责该实体的一致性维护

### Skill ↔ Brain 闭环

```
复杂任务完成 → .learnings/ 沉淀规律
.pattern confirmed → 升级进 brain/concepts/
```

---

## 与 skill-evolution-manager 的区别

| | skill-evolution-manager | brain-maintenance |
|--|--|--|
| 目标 | Skill 的进化 | 记忆层的纪律 |
| 入口 | `.learnings/` | `brain/` |
| 粒度 | 单个 Skill | 全局实体/概念 |
| 触发 | 对话结束复盘 | 任何新知识输入 |

两者协同：skill-evolution-manager 提炼规律 → brain-maintenance 把确认的模式写入 brain/concepts/


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.