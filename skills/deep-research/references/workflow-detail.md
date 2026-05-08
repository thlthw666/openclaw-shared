---
description: "六阶段深度研究工作流详细指令 v2。基于 IterResearch 范式，核心改变：演进报告替代原始堆叠，Interaction Scaling 替代固定轮次上限。"
---

# 深度研究工作流详细指令 v2

## 执行前准备

1. 确认用户问题，判断复杂度，选择模式（quick/standard/deep）
2. 初始化演进报告框架（见 `evolving-report.md`）
3. 初始化状态：`loop_count = 0`
4. 根据模式确定参数：`max_queries`、`soft_limit`、`hard_limit`

| 模式 | max_queries | soft_limit | hard_limit |
|------|------------|------------|------------|
| quick | 1-2 | 3轮 | 10轮 |
| standard | 3 | 15轮 | 30轮 |
| deep | 3-5 | 30轮 | 50轮 |

---

## Phase 1: 问题拆解 + 查询生成

**输入：** 用户原始问题
**输出：** 查询列表 `[{query, researchGoal}, ...]`

步骤：
1. 分析问题涉及的维度（参照 dimensional-expansion.md 的 L1-L7 框架）
2. 为每个维度生成一条搜索查询
3. 每条查询附带 researchGoal：说明「为什么搜这个」+「拿到结果后怎么推进研究」
4. 注入时效性：查询中加入年份或「最新」「2025」等
5. quick 模式：1-2 条查询；standard：3 条；deep：3-5 条

→ 详细 Prompt 模板见 `query-generation.md`

---

## Phase 2: 并行搜索

**输入：** 查询列表
**输出：** 每条查询的搜索结果

执行命令：
```bash
node /root/.openclaw/skills/deep-research/search.mjs \
  --queries '<查询列表JSON>' \
  --engine auto \
  --max-results 5
```

检查返回的 `errors` 数组：
- 如果某条查询失败但其他成功 → 继续，记录错误
- 如果全部失败 → 尝试用 web_fetch 直接搜索作为兜底
- auto 模式回退链：Grok → Bocha → SearXNG → Tavily

---

## Phase 3: Learnings 提炼

**输入：** 搜索结果
**输出：** learnings 列表 + followUpQuestions + sources

优先用脚本提取：
```bash
node /root/.openclaw/skills/deep-research/extract_learnings.mjs \
  --input /tmp/search_output.json \
  --question "用户原问题" \
  --mode standard
```

如需人工补充：
1. 阅读该查询的所有搜索结果（标题 + 摘要）
2. 结合 researchGoal，提取 3-5 条 learnings
3. 每条 learning 必须满足质量标准（见 `learnings-extraction.md`）
4. 记录来源 URL 到 sources 列表
5. 生成 2-3 条 followUpQuestions
6. 将新 learnings 追加到演进报告对应章节

---

## Phase 4: 深度抓取（standard/deep 模式）

**输入：** 搜索结果中的 URL 列表
**输出：** 额外 learnings

步骤：
1. 从搜索结果中挑选最有价值的 URL（权威来源、信息量大、与研究目标直接相关）
2. 用 web_fetch 获取完整页面内容
3. 从完整内容中提取额外 learnings（同 Phase 3 的质量标准）
4. 每轮最多抓取：standard 2 个 URL，deep 3 个 URL

**跳过条件：**
- quick 模式：跳过
- URL 是搜索引擎页面、登录页、404 → 跳过
- 页面内容太短（< 200 字）→ 跳过

**注意：** 深度抓取后仍需回到 Phase 5 做演进报告压缩。

---

## Phase 5: 演进报告压缩 + 动态迭代判断（核心）

### 5a. 演进报告更新

将本轮所有新 learnings 合并进演进报告：
1. 追加到报告相关章节（不存在则创建）
2. 重复信息合并（保留最详细版本）
3. 无关信息丢弃
4. 更新演进轮次计数、报告状态百分比
5. 明确"下一步行动"和"待验证假设"

→ 演进报告格式见 `evolving-report.md`

### 5b. 丢弃原始数据

压缩完成后**立即丢弃**：
- ❌ 本轮原始搜索结果
- ❌ 本轮原始 learnings 列表
- ❌ 已读过的 URL 内容

演进报告是唯一状态载体，上下文不再随轮次膨胀。

### 5c. 动态迭代判断（Interaction Scaling）

**关卡A：核心问题回答度**
- 用户每个子问题是否都有答案？
- 每个答案是否有具体数据/日期/来源支撑？
- 是否有悬空假设（未经证实的关键断言）？
→ 全部满足 → **STOP → Phase 6**

**关卡B：模式深度要求**
- quick/standard/deep 各有对应的 L 维度覆盖要求
→ 达到要求 → **STOP → Phase 6**

**关卡C：边际收益评估**
- 连续 2 轮新增 learnings < 3 条？
- 信息重复率 > 60%？
- token 消耗 > 80% 预算？
- 权威来源已全部覆盖？
→ 任一满足 → **STOP → Phase 6**

**继续探索**：以上均不满足 且 loop_count < 硬上限 → 回到 Phase 2

详细协议见 `interaction-scaling.md`。

---

## Phase 6: 综合报告

**输入：** 演进报告（完整文本）
**输出：** 结构化研究报告

步骤：
1. 基于演进报告（而非原始堆叠）组织报告结构
2. 按 L1-L7 维度分组，不按搜索轮次分组
3. 每条关键信息标注来源 URL
4. 不要提及内部研究过程（不说「经过三轮搜索」「在第二轮中发现」）
5. 报告格式见 `report-template.md`

---

## 错误处理

| 错误场景 | 处理方式 |
|---------|---------|
| 搜索脚本执行失败 | 用 web_fetch 直接搜索兜底 |
| 某条查询无结果 | 跳过，继续其他查询 |
| web_fetch 抓取失败 | 跳过该 URL，继续其他 |
| learnings 提取质量差 | 在演进报告更新阶段识别，下轮补搜 |
| 演进报告超过 8000 tokens | 触发压缩合并（同类型信息合并） |
| 达到硬上限（50轮） | 强制进入 Phase 6 |

---

## v1 → v2 执行差异速查

| 场景 | v1 行为 | v2 行为 |
|------|--------|--------|
| 每轮原始结果 | 永久保留在 context | 压缩进演进报告后丢弃 |
| max_loops 达到 | 强制停止 | 触发质量关卡评估（可能继续） |
| 轮次到但信息不够 | 停止（次优） | 继续探索直到质量关卡通过 |
| 提前达到质量 | 仍需跑完 max_loops | 立即主动终止（Interaction Scaling） |
| 中间态可追溯性 | 无 | 每轮演进报告可完整回溯 |
