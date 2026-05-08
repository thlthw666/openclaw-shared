# Brain SCHEMA — 知识编译操作契约

> 所有 agent 必须遵守的 brain 编译规则。这是 brain 作为"持久记忆层"的核心约束。

---

## 一、文件结构

```
/root/.openclaw/brain/
├── SCHEMA.md              ← 本文件（操作契约）
├── log.md                 ← 全局知识编译日志
├── index.md               ← 全局索引（实体 + 概念总览）
├── RESOLVER.md            ← 建档决策树（已有）
├── people/                ← 具体的人
├── companies/             ← 具体公司/组织
├── projects/              ← 在做的项目
├── concepts/               ← 思维框架/概念
├── originals/             ← 原创想法/原始洞察
├── media/                 ← 公开内容（文章/视频）
└── inbox/                 ← 未知归属（待分类）
```

---

## 二、实体文件标准格式

每个实体文件（people/companies/projects/*）必须包含以下章节：

```markdown
# {实体名}

> 一句话描述实体是什么

## State
- **关系:**
- **关键属性:**
- **当前位置/阶段:**

## What They Are Like（Compiled Truth）
- [判断来源] 具体描述...

## Trajectory
- 简要时间线...

## Contact / See Also
- 相关链接...

---

## Timeline
- **{日期}** | {事件摘要} [来源: 来源]
```

**格式规则：**
- `State` = 当前快照（最新判断）
- `What They Are Like` = **Compiled Truth 通用标题**（允许变体，见下）
- `Timeline` = 只追加，不修改历史行；**最新事件在前（降序）**

**What They Are Like 章节的允许变体：**

不同类型实体允许不同的习惯标题，lint 工具统一视为合规：

| 实体类型 | 允许的标题 |
|---|---|
| 人物 | `What They Are Like` / `What He Believes` / `What She Believes` |
| 概念/项目 | `What They Are Like` / `What It Is` / `What It Does` |
| 偏好/关怀 | `What They Care About` |

**核心判断标准：** 只要该节包含 **Compiled Truth**（综合判断而非流水账），无论标题是什么，都是合规的。

---

## 三、Compiled Truth 编写规则

**触发条件：**
- 同一实体被观察到第二次及以后
- 用户做出了关键决策或判断
- 发现了新的能力/限制/偏好

**编写原则：**
1. 合并多次观察，形成综合判断（不是罗列每次观察）
2. 标注信息来源（`[观察]` / `[用户告知]` / `[分析推断]`）
3. 区分事实（observation）和判断（interpretation）
4. Compiled Truth 是"我当前对这个实体的最佳认知"，不是"我记录过的所有事情"

**反例（禁止）：**
```markdown
❌ 2026-04-01: 用户说石头哥喜欢直接风格
❌ 2026-04-02: 用户确认石头哥不喜欢废话
```
→ 应该合并为：
```markdown
✅ 石头哥偏好直接、简洁风格，反感废话和套话 [用户确认，2026-04]
```

---

## 四、Timeline 编写规则

**触发条件：**
- 任何新信息出现时追加
- 结论发生变化时追加（不是覆盖，是追加新结论）

**格式：**
```
- **{YYYY-MM-DD}** | {事件/判断摘要} [来源: 来源]
```

**原则：**
- 只追加，不修改历史行
- 重大结论变更时，在 Timeline 末尾标注"**修正**：..."并引用历史判断

---

## 五、ingest 标准流程

所有外部来源（微信文章、飞书文档、网页）必须走 ingest：

```
原始材料 → originals/归档 → 实体文件更新 → log.md记录
```

**具体步骤：**
1. 原始材料存入 `originals/{category}/{YYYY-MM-DD}-{slug}.{ext}`
2. 提炼 key information → 更新对应实体或新建实体
3. log.md 追加一行记录本次 ingest

**禁止行为：**
- ❌ 跳过 originals 直接改实体文件
- ❌ 把原始材料直接扔进聊天记录不归档

---

## 六、跨 agent 共享规则

**读：**
- 每次启动时读取相关实体文件（不是全量读，是按需读）
- 通过 `index.md` 快速定位相关实体

**写：**
- 写入时在 Timeline 标注 agent 名称（如 `[tech-explorer-agent]`）
- 同一实体的 Compiled Truth 以"最后写入者+主负责 agent"为准
- 主负责 agent 负责该实体的一致性维护

**冲突处理：**
- 同一实体被多个 agent 同时更新 → 以主负责 agent 的判断为准
- 若判断矛盾 → 在 Timeline 中保留两个版本，标注分歧

---

## 七、lint 自检规则（每月）

**必检项：**
1. 孤儿页（没有被任何页面引用的页面）
2. 矛盾（Timeline 同一实体前后结论冲突）
3. 过期（超过 60 天无更新的实体）
4. 空洞（Compiled Truth 为空或仅有标题）
5. 断链（See Also / backlinks 指向不存在的文件）

**执行：**
```bash
python3 /root/.openclaw/skills/brain-maintenance/scripts/brain_lint.py
```

---

## 八、Skill ↔ Brain 闭环

```
复杂任务完成 → .learnings/ 沉淀规律
.pattern confirmed → 升级进 brain/SCHEMA.md 或对应实体
```

- skill-evolution-manager 负责把 .learnings 写入 skill 的 evolution.json
- 当某规律被多个 agent 验证后 → 写入 brain/concepts/

---

## 九、达尔文进化机制（2026-04-14 新增）

> 灵感来源：花叔《达尔文.skill》+ Karpathy autoresearch
> 核心原则：**棘轮机制 + 独立评分 + 双重评估 + 人在回路**

### 九条核心原则

**① 单一资产原则**
每次只改一个文件/一个维度。禁止同时改多个文件导致无法判断哪个改动有效。

**② 双重评估原则**
- **结构评分**（60%）：格式规范、步骤清晰、路径存在、无明显错误
- **实测评分**（40%）：实际调用 skill/brain 后，输出质量是否提升
- 权重分配表明态度：**实际效果比纸面规范重要**

**③ 棘轮机制（核心）**
分数只能升，不能降。改完之后比改前差？revert，当这次修改没发生过。
- 每次重大 ingest/update 前做快照
- 改完跑 lint 评分
- 分数没涨或下降 → 自动回滚快照

**④ 独立评分原则**
改 brain 文件的 agent ≠ 评分的 agent。自己改完自己评 = 年终自评给自己打"超出预期"。
→ 评分必须由独立子 agent 执行

**⑤ 人在回路原则**
机器做初筛，人做终审。关键判断（重大结论变更、核心判断被修正）必须由人确认。

**⑥ 增量原则**
每次 ingest 只追加，不覆盖历史。Compiled Truth 可以重写，但 Timeline 历史行永不删除。

**⑦ 快照原则**
每次有潜在破坏性的修改前，先打快照。快照存档于 `brain/.snapshots/`。

**⑧ 迁移性原则**
任何有明确评估标准的资产，都可以套"自主实验 + 只保留改进"的框架。

**⑨ 时间站在你这边原则**
你不需要每一步都走对，你只需要确保走错的那步不留痕迹。

### 进化循环（标准流程）

```
Phase 0: 快照 — 保存当前状态
Phase 1: 评分 — 跑 lint 获取基线分数
Phase 2: 改一个维度 — 精准定位最低分维度，针对性修改
Phase 3: 重新评分 — 独立 agent 打分
Phase 4: 判断 — 分数涨了？保留。分数降了？revert。
Phase 5: 人在回路终审 — 关键变更由人确认
```

### Snapshot 实现

```bash
# ingest 时自动快照
python3 brain_ingest.py --url "..." --title "..." --snapshot

# 手动快照
python3 brain_ingest.py --snapshot-only --entity "汤安"

# 回滚
python3 brain_ingest.py --revert --entity "汤安" --snapshot-id "2026-04-14-001"
```

---

## 十、约束先行原则（2026-04-14 新增）

> 灵感来源：卡兹克《用好 Agent 最重要的技巧不是 Skills，是这四个字》
> 核心原则：**在任何工作开始前，先把规范定好。规则从顶层穿透，一层套一层。**

### 约束层级体系（与卡兹克 CLAUDE.md 体系对齐）

```
顶层（全局不变）
  SOUL.md = Agent 身份、原则、工作哲学
  AGENTS.md = 本 workspace 的基础工作流规则
      ↓
中层（项目/任务级）
  brain/SCHEMA.md = 知识编译操作契约（brain 宪法）
  每个项目的 CLAUDE.md / AGENTS.md = 项目专属约束
      ↓
底层（执行时）
  Skill 的 SKILL.md = 具体操作规范
  Trajectory 日志 = 执行轨迹记录
```

### 核心规矩

**开工前必读：** 任何任务进来，第一件事是读对应层级的约束文档，没有就新建。

**没有规范不动手：** 如果一个 workspace/项目没有 AGENTS.md，先建约束文档，再开始干活。这是铁律。

**规则腐化禁止：** 约束被绕过但没有更新 → 等于约束在腐化。发现约束与实践不符，立即更新文档，再改实践。

**参考文档：** 卡兹克全局 CLAUDE.md 模板（https://gist.github.com/kejiandefengxiang 搜索 CLAUDE.md）

---

*本文档是 brain 的操作宪法。所有 agent 必须遵守。*
*修改需经过至少两个 agent 验证后生效。*
*达尔文进化机制是生存能力的核心保障——时间站在我们这边。*
*约束先行是执行纪律的核心保障——没有规范的工作空间不动手。*
