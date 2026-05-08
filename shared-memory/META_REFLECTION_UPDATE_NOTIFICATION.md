# 元反思规则更新通知（2026-04-30）

> 本文件记录六代理必须遵守的元反思规则更新。
> 所有代理启动时必须读取本文件，并同步到本地 AGENTS.md。

---

## 更新来源

**文章**：《MEMORY.md 越写越大 - 这不是 bug，是你没想清楚记忆该怎么用》  
**作者**：夜猫子弦月 · MeowClaw Lab  
**链接**：https://mp.weixin.qq.com/s/8GAyHdkqVVo6OA-EhUev3A  
**更新日期**：2026-04-30

---

## 核心问题

### 问题描述
MEMORY.md 持续增长，超过 12,000 字符后被 OpenClaw 截断，Agent 看不到完整记忆。

### 根本原因
1. **Activity Memory 默认只写不删**，追加模式导致文件膨胀
2. **截断是静默的**，日志里只有一行 WARN，TUI 不主动提示
3. **截断策略是保头保尾、丢中间**，最重要的内容往往在中段，反而最先进入盲区
4. **没有区分注入层和检索层**，把流水账当记忆

---

## 两层记忆架构（必须理解）

### 注入层（Bootstrap 文件）
- **路径**：`MEMORY.md`, `SOUL.md`, `AGENTS.md`, `USER.md`
- **特点**：每次会话自动加载，有大小上限（单文件 12,000 字符，总上限 60,000 字符）
- **适合内容**：每次对话都需要知道的核心信息
- **不适合内容**：流水账、临时任务上下文、一次性结果

### 检索层（Daily Log + Memory System）
- **路径**：`memory/YYYY-MM-DD.md`, `memory-system/*.md`
- **特点**：通过 `memory_search` 按需获取，没有大小限制
- **适合内容**：日积月累的流水账、历史任务记录、详细上下文
- **检索方式**：`memory_search("关键词")`

---

## 强制规则（P0 - 所有代理必须遵守）

### 1. MEMORY.md 写入约束

**核心原则**：MEMORY.md 不是日记本，是精华本。

**写入规则**：
- **MEMORY.md 只写持久、跨会话有效的信息**：
  - 稳定偏好（"我喜欢简洁的代码"）
  - 长期决策（"不再使用 X 技术栈"）
  - 进行中的长期项目（"正在开发 Y 系统"）
- **单次任务的上下文、临时结果写到 `memory/YYYY-MM-DD.md`**
- **写入 MEMORY.md 之前，检查是否已有相同或相似条目**：
  - 有则更新，不重复追加
  - 用 `memory_search` 先查一遍
- **MEMORY.md 总长度超过 8000 字符时**：
  - 先整理合并，再写入
  - 不直接追加
  - 删除过时条目

### 2. 目标大小

**保持在 6,000 字符以内**，留足截断缓冲（OpenClaw 单文件上限 12,000 字符）。

### 3. 结构要求

**从重要到次要排列**（截断保头保尾、丢中间）：

```markdown
## 核心偏好 [每次都需要的、关于我的根本性设定]
## 进行中的项目 [当前活跃的长期任务上下文]
## 重要决策 [做过的、不想反复解释的决定]
## 最近更新 [近两周的重要变化，定期清理]
```

### 4. 维护节奏

| 频率 | 动作 |
|------|------|
| 每天 | 如果会话触发了 compaction flush，Agent 会自动把当次运行日志写入 `memory/YYYY-MM-DD.md` |
| 每周 | 回顾 MEMORY.md，删除过时条目，把上周日志里的重要决策升级进来 |
| 随时 | 用 `/context list` 检查注入状态，发现 TRUNCATED 立即整理 |

### 5. 检查命令

**在 OpenClaw TUI 里运行**（不是终端命令）：
```
/context list
```

**输出示例**：
```
- MEMORY.md: TRUNCATED | raw 13,900 chars (~3,475 tok) | injected 12,000 chars (~3,000 tok)
```

**三种状态**：
- `OK`：raw = injected，文件完整注入，无截断
- `TRUNCATED`：raw > injected，有内容被截断，Agent 看不到文件全貌
- `MISSING`：文件不存在或路径有问题，完全没有注入

---

## 立即行动（所有代理）

### 1. 检查当前状态
```
/context list
```
如果 MEMORY.md 显示 `TRUNCATED` 或 raw 字符数 > 8,000，立即整理。

### 2. 整理 MEMORY.md
- 删除过时条目（临时任务、已改掉的偏好）
- 把"重要但不需要每次都加载"的内容移到 `memory/YYYY-MM-DD.md`
- 只保留真正要在每个会话生效的内容

### 3. 同步到本地 AGENTS.md
把本文件中的"记忆写入约束"规则复制到本地 `AGENTS.md` 的"记忆管道协议"章节下方。

### 4. 启用截断警告
在 `~/.openclaw/openclaw.json` 里设置：
```json5
{
  "agents": {
    "defaults": {
      "bootstrapPromptTruncationWarning": "always"
    }
  }
}
```
截断时 TUI 会提示，不再需要翻日志才知道。

---

## 验证机制

**每个代理启动时**：
1. 读取本文件
2. 检查 MEMORY.md 大小（`wc -c MEMORY.md`）
3. 如果 > 8,000 字符，触发整理流程

**每次写入 MEMORY.md 前**：
1. 先用 `memory_search` 检查是否已有相似条目
2. 检查当前文件大小
3. 如果接近上限，先整理再写入

**每周维护**：
1. 回顾 MEMORY.md
2. 删除过时条目
3. 升级重要决策
4. 用 `/context list` 验证注入状态

---

## 最后更新

- **2026-04-30 16:36**：初始版本，基于《MEMORY.md 越写越大》文章
- **适用范围**：所有六代理（general-agent, trend-agent, stock-agent, paper-agent, invest-agent, travel-agent）

---

## 参考资料

- 原文：https://mp.weixin.qq.com/s/8GAyHdkqVVo6OA-EhUev3A
- OpenClaw 官方文档：https://docs.openclaw.ai/concepts/context
- 社区 Issue #42877：compaction 后记忆写入约束失效问题
