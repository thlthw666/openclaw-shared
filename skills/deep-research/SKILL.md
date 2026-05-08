---
description: 深度研究技能：拆问题→并行搜索→提炼Learnings→演进报告压缩→动态迭代→综合报告。支持Interaction Scaling和演进式报告范式。支持Grok+Bocha+SearXNG+Tavily多引擎，中英文研究。
metadata: {}
name: deep-research
---



# 深度研究（Deep Research）v2

基于 IterResearch（ICLR'26）范式：像人类研究员一样做深度调研，但让 Agent 学会「边做边清理工作台」。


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


## 核心升级（v2 vs v1）

| 改进点 | v1（旧） | v2（新增） |
|--------|---------|----------|
| 状态载体 | 原始搜索结果 + learnings 累积 | 演进式报告（Evolving Report）是唯一状态载体 |
| 循环上限 | max_loops 硬封顶 | Interaction Scaling：动态决定继续或终止 |
| 压缩时机 | 接近 context 上限才压缩 | 每轮结束后主动压缩进演进报告，丢弃原始结果 |
| 终止判断 | 轮次到就停 | 主动质量关卡：演进报告请完整回答用户问题 |
| 轨迹复用 | 无中间态轨迹 | 每轮演进报告可回溯、可复用为训练信号 |

## 触发条件

当用户请求满足以下任一条件时激活：
- 明确要求「深度研究」「调研」「research」
- 问题需要多源信息交叉验证（如竞品分析、行业报告、技术选型）
- 简单搜索无法回答的复杂问题（需要拆解子问题）

---

## 六阶段工作流 v2

### Phase 1: 问题拆解 + 查询生成
分析用户问题复杂度，选择模式（quick/standard/deep）。
生成搜索查询列表，每条含 query + researchGoal。
→ 详见 `references/query-generation.md`

### Phase 2: 并行搜索
调用搜索脚本执行所有查询，收集原始结果。
检查错误，记录但不中断流程。
→ 详见 `references/search-config.md`

### Phase 3: Learnings 提炼
从搜索结果中提取精炼事实（learnings），要求信息密集、含具体实体和数据。
同时生成 followUpQuestions，累积到全局列表。
→ 详见 `references/learnings-extraction.md`

### Phase 4: 深度抓取（standard/deep）
挑选高价值 URL，用 web_fetch 获取完整内容，提取额外 learnings。
每轮最多抓取 2-3 个 URL。

### Phase 5: 演进报告压缩 + 动态迭代判断（核心新增）

**这是 v2 与 v1 本质区别所在。**

**5a. 演进报告更新：**
将本轮所有新 learnings 合并进演进报告（Evolving Report）：
- 新信息直接追加到报告相关章节
- 与已有信息重复的，执行合并（保留最详细版本）
- 无关信息丢弃

**5b. 丢弃原始结果：**
压缩完成后，**立即丢弃本轮所有原始搜索结果和原始 learnings 文本**。
演进报告是唯一状态载体，上下文不再随轮次膨胀。

→ 详见 `references/evolving-report.md`

**5c. 动态迭代判断（Interaction Scaling）：**
```text
检查演进报告，是否满足以下"主动终止质量关卡"：

1. is_sufficient：演进报告请完整回答用户原始问题。
   - 核心维度是否全部覆盖。（参照 dimensional-expansion.md 的 L1-L7）
   - 关键数据是否有具体数字/日期/来源。
   
2. 如果 is_sufficient == true：
   → 进入 Phase 6（综合报告）
   
3. 如果 is_sufficient == false：
   → 生成针对性 follow_up_queries，回到 Phase 2
   → 不受固定轮次上限限制（但单次任务最大探索量设硬上限 50 轮防止死循环）
```

**Interaction Scaling 核心逻辑：**
- max_loops 不是"到就停"，而是"信息够了就停"的参考上限
- 模型每轮评估演进报告的完整度，自主决定是否继续
- 大多数任务在 5-15 轮完成，极少数复杂任务可能需要更多轮次

→ 详见 `references/interaction-scaling.md`

### Phase 6: 综合报告
基于演进报告生成结构化研究报告，标注来源，不提及内部过程。
→ 详见 `references/report-template.md`

---

## 演进报告（Evolving Report）格式

每轮迭代后，演进报告必须包含：

```
# 研究主题：[用户原始问题]

## 基本面（核心维度）
- [learnings...]
## 延伸维度
- [learnings...]
## 待验证假设
- [尚未确认的信息，标注"待核实"]
## 已排除方向
- [明确排除的假设，减少重复探索]
## 当前研究状态
- 已覆盖维度：L1, L2, ...
- 仍缺维度：L3, L5（待补）
- 数据充实度：70%（缺少XX具体数字）
```

演进报告是**唯一**贯穿全程的上下文载体，所有 Phase 都围绕它运转。

---

## 搜索脚本调用

```bash
node /root/.openclaw/skills/deep-research/search.mjs \
  --queries '[{"query":"搜索词","researchGoal":"目标"}]' \
  --engine auto \
  --max-results 5
```

---

## 三档深度配置（v2）

| 模式 | 基础查询数 | 最大交互轮次 | 深度抓取 | 适用场景 |
|------|-----------|------------|---------|---------|
| quick | 1-2 | 动态（通常1-2轮） | 否 | 简单事实查询 |
| standard | 3 | 动态（通常3-5轮） | 2 URL/轮 | 大多数研究任务 |
| deep | 3-5 | 动态（通常5-15轮，可达50轮） | 3 URL/轮 | 复杂分析课题 |

---

## References 索引（v2 新增）

| 文档 | 描述 | 何时读取 |
|------|------|---------|
| workflow-detail.md | 六阶段工作流完整执行指令 | 每次执行深度研究时 |
| learnings-extraction.md | Learnings 提炼的质量标准 | Phase 3 提取时 |
| query-generation.md | 问题拆解和查询扩展 | Phase 1 生成查询时 |
| evolving-report.md | 演进报告格式与压缩协议（v2新增） | Phase 5a 压缩时 |
| interaction-scaling.md | 动态迭代判断与主动终止质量关卡（v2新增） | Phase 5c 迭代判断时 |
| reflection-guide.md | 反思评估框架（保留，v2中降为辅助） | Phase 5c 辅助判断时 |
| dimensional-expansion.md | 七层维度扩展模型 | deep 模式研究时 |
| report-template.md | 最终报告格式模板 | Phase 6 写报告时 |
| search-config.md | 搜索引擎配置和故障排查 | 搜索出问题时 |

---

## v2 迁移说明

- **完全兼容 v1**：v1 的 SKILL.md 备份在 `deep-research.bak.2026-04-15/`
- **核心改变**：Phase 5 从"反思迭代"升级为"演进报告压缩 + 动态迭代判断"
- **使用习惯不变**：触发条件、搜索脚本调用、三档配置完全不变
- **适用升级场景**：复杂研究课题（行业分析、竞品调研、政策研究、技术选型）效果提升最明显
- **simple 任务**：quick 模式本身轮次就少，v1/v2 差异不大

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.

### User Preferences
- 中文大宗商品研究优先使用百度搜索页直接 web_fetch，而非 SearXNG/Tavily
- 每轮搜索后提炼 learnings 而非传递原始结果，单条 learning 控制在 50 token 以内
- 反思驱动维度扩展：核心层→区域/技术面→产业链/政策→公司/关联品种→历史/环保→综合分析
- 搜索引擎耗尽后切换纯分析模式：交叉验证、量化打分、情景推演

### Known Fixes & Workarounds
- SearXNG 对中文大宗商品查询质量极差（relevance score 全为 0），Bing 后端返回的是通用知识而非行业数据
- Tavily 对中文查询可能超时无响应，需设置 45s timeout 并准备降级方案
- 东方财富(eastmoney)、生意社(100ppi)、我的钢铁(mysteel) 等站点使用动态渲染，web_fetch 直接抓取返回 404，不可用
- 新浪财经期货页面可以 200 但内容是乱码（编码问题），提取不到有效数据
- 百度搜索约 10 次后触发验证码（IP 级别），需要控制请求节奏或准备多引擎降级
- Bing 中文搜索返回完全不相关结果（游戏、家具修复等），不适合中文专业领域搜索
- Sogou 搜索同样快速触发反爬验证码
- Google web_fetch 直接 fetch failed
- DuckDuckGo HTML 模式 fetch failed
- web_fetch 屏蔽 localhost，无法直接调用本地 SearXNG，需通过 exec+curl 绕行

### Custom Instruction Injection

中文搜索查询设计两个技巧：(1)关键词堆叠——百度对长查询容忍度高，把多个关键概念塞进一条查询；(2)时间锚定——每条查询带年份(2025/2026)确保时效性。并行发出多个 web_fetch，部分失败不影响整体。