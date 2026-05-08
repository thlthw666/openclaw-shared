# SKILL0 集成总工单（阶段 1-3）

**创建时间**: 2026-04-21 16:14  
**负责代理**: tech-explorer-agent  
**目标**: 将 SKILL0 论文核心思想集成到 Skill-Governor v2  
**预期收益**: Token 开销 ↓ 60-80%，成功率 ↑ 10-15%，成本 ↓ 50-70%

---

## 总工单状态追踪

| 阶段 | 工单 | 状态 | 预计时间 | 实际时间 | 负责人 |
|------|------|------|---------|---------|--------|
| **阶段 1** | WO-S1-101 | ✅ 已完成 | 30min | 15min | subagent |
| **阶段 1** | WO-S1-102 | ✅ 已完成 | 45min | 20min | subagent |
| **阶段 1** | WO-S1-103 | ✅ 核心完成 | 30min | 15min | subagent |
| **阶段 1** | WO-S1-104 | ⏳ 待执行 | 20min | - | subagent |
| **阶段 2** | WO-S2-201 | ⏳ 待执行 | 60min | - | subagent |
| **阶段 2** | WO-S2-202 | ⏳ 待执行 | 60min | - | subagent |
| **阶段 2** | WO-S2-203 | ⏳ 待执行 | 45min | - | subagent |
| **阶段 2** | WO-S2-204 | ⏳ 待执行 | 30min | - | subagent |
| **阶段 3** | WO-S3-301 | ⏳ 待执行 | 90min | - | subagent |
| **阶段 3** | WO-S3-302 | ⏳ 待执行 | 45min | - | subagent |
| **阶段 3** | WO-S3-303 | ⏳ 待执行 | 60min | - | subagent |
| **阶段 3** | WO-S3-304 | ⏳ 待执行 | 30min | - | subagent |
| **验收** | WO-S3-305 | ⏳ 待执行 | 60min | - | subagent |

**总预计时间**: 8.5 小时  
**并行执行**: 预计 3-4 小时完成

---

## 阶段 1：技能分组与压缩（立即可做）

### WO-S1-101: 技能类别映射表
**目标**: 减少检索噪声 30%，提升精准度

**交付物**:
- `scripts.v2/core/skill_category_map.py` (200 行)
- 单元测试 `tests/test_skill_category_map.py` (10 个测试)
- 集成到 `meta_gate.py`

**验收标准**:
- [ ] 支持 5 大类别：task_decomposition / cost_optimization / quality_assurance / runtime_governance / visualization
- [ ] `get_relevant_skills(category)` 返回正确技能列表
- [ ] 集成到 `meta_gate.py` 任务分类后自动调用
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 类别划分是否 MECE（互斥且穷尽）？
- 是否有技能被遗漏或重复分类？
- 集成点是否会引入性能瓶颈？

---

### WO-S1-102: 技能压缩引擎
**目标**: Token 开销减少 40-60%

**交付物**:
- `scripts.v2/core/skill_compressor.py` (400 行)
- 单元测试 `tests/test_skill_compressor.py` (15 个测试)
- 集成到 `decompose_task.py`

**验收标准**:
- [ ] 支持 4 种压缩模式：summary / signature / examples / visual
- [ ] `compress_skill(content)` 返回压缩后内容
- [ ] 压缩率 ≥ 40%（对比原始技能文档）
- [ ] 保留核心信息（摘要 + 函数签名 + 2 个示例）
- [ ] 集成到 `decompose_task.py` 技能注入前自动调用
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 压缩后是否丢失关键信息？
- 视觉渲染（Mermaid 流程图）是否真的比文本更紧凑？
- 压缩开销是否会抵消 Token 节省？

---

### WO-S1-103: 技能预算管理器
**目标**: 动态控制技能注入数量

**交付物**:
- `scripts.v2/core/skill_budget_manager.py` (300 行)
- 单元测试 `tests/test_skill_budget_manager.py` (12 个测试)
- 集成到 `orchestrate_execution.py`

**验收标准**:
- [ ] 支持 3 档预算：简单任务 ≤3 / 中等任务 ≤6 / 复杂任务 ≤10
- [ ] `allocate_budget(complexity)` 根据任务复杂度分配预算
- [ ] `decay_budget(success_rate)` 根据成功率衰减预算（模拟 SKILL0 线性衰减）
- [ ] 集成到 `orchestrate_execution.py` 任务编排时自动调用
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 任务复杂度如何量化？（工具调用次数？预估时间？）
- 预算衰减公式是否合理？（是否会过早撤除技能？）
- 是否需要"最小预算"防止过度撤除？

---

### WO-S1-104: 阶段 1 集成测试与文档
**目标**: 验证阶段 1 整体效果

**交付物**:
- 集成测试 `tests/integration/test_stage1_integration.py` (20 个测试)
- 性能基准测试 `benchmarks/stage1_benchmark.py`
- 更新 `SKILL.md` 阶段 1 使用说明
- 生成 `STAGE1_REPORT.md` 效果报告

**验收标准**:
- [ ] 端到端测试：任务分类 → 技能检索 → 压缩 → 预算分配
- [ ] Token 开销减少 ≥ 40%（对比阶段 0）
- [ ] 任务成功率提升 ≥ 5%（对比阶段 0）
- [ ] 无性能退化（延迟增加 <10%）
- [ ] 文档完整（使用说明 + 效果报告）

**批判性检查点**:
- 基准测试是否覆盖真实场景？
- 效果报告是否有数据支撑？
- 是否有边界情况未覆盖？

---

## 阶段 2：技能掌握度评估（中期目标）

### WO-S2-201: 技能有用性评分器
**目标**: 评估每个技能的"策略内有用性"

**交付物**:
- `scripts.v2/evolution/skill_usefulness_scorer.py` (400 行)
- 单元测试 `tests/test_skill_usefulness_scorer.py` (15 个测试)
- 集成到 `auto_evolve.py`

**验收标准**:
- [ ] `score_skill(skill_id, history)` 返回有用性评分（0-1）
- [ ] 评分公式：成功率 × 使用频率
- [ ] `should_keep_skill(skill_id, threshold)` 判断是否保留
- [ ] 支持历史数据回溯（最近 100 次任务）
- [ ] 集成到 `auto_evolve.py` 定期评估（每日一次）
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 评分公式是否合理？（是否需要加权？）
- 阈值如何设定？（0.5 是否过高或过低？）
- 是否需要考虑"技能依赖关系"？（某些技能必须配套使用）

---

### WO-S2-202: 技能掌握度追踪器
**目标**: 记录模型对每个技能的掌握程度

**交付物**:
- `scripts.v2/evolution/skill_mastery_tracker.py` (500 行)
- 单元测试 `tests/test_skill_mastery_tracker.py` (18 个测试)
- 持久化存储 `data/skill_mastery.db` (SQLite)
- 集成到 `record_execution.py`

**验收标准**:
- [ ] `update_mastery(skill_id, success)` 更新掌握度
- [ ] `is_mastered(skill_id, threshold)` 判断是否已掌握
- [ ] 掌握度公式：成功率 + 连续成功加成
- [ ] 支持历史数据持久化（SQLite）
- [ ] 集成到 `record_execution.py` 每次任务完成后自动更新
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 掌握度公式是否合理？（连续成功加成如何计算？）
- 阈值如何设定？（0.9 是否过高？）
- 是否需要"遗忘机制"？（长时间未使用的技能掌握度衰减）

---

### WO-S2-203: 自适应技能注入器
**目标**: 根据掌握度动态调整技能注入策略

**交付物**:
- `scripts.v2/core/adaptive_skill_injector.py` (350 行)
- 单元测试 `tests/test_adaptive_skill_injector.py` (12 个测试)
- 集成到 `decompose_task.py`

**验收标准**:
- [ ] `inject_skills(task, skills)` 返回注入策略
- [ ] 已掌握技能：只注入摘要（压缩版）
- [ ] 未掌握技能：注入完整版
- [ ] 支持"强制完整注入"模式（高风险任务）
- [ ] 集成到 `decompose_task.py` 技能注入时自动调用
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 如何判断"高风险任务"？（是否需要用户手动标记？）
- 摘要版是否足够？（是否会导致任务失败？）
- 是否需要"降级机制"？（摘要版失败后自动切换完整版）

---

### WO-S2-204: 阶段 2 集成测试与文档
**目标**: 验证阶段 2 整体效果

**交付物**:
- 集成测试 `tests/integration/test_stage2_integration.py` (25 个测试)
- 性能基准测试 `benchmarks/stage2_benchmark.py`
- 更新 `SKILL.md` 阶段 2 使用说明
- 生成 `STAGE2_REPORT.md` 效果报告

**验收标准**:
- [ ] 端到端测试：掌握度追踪 → 有用性评分 → 自适应注入
- [ ] 技能依赖性降低 ≥ 50%（对比阶段 1）
- [ ] 长期成本节省 ≥ 30%（对比阶段 1）
- [ ] 无性能退化（延迟增加 <10%）
- [ ] 文档完整（使用说明 + 效果报告）

**批判性检查点**:
- 如何量化"技能依赖性"？（移除技能后成功率下降幅度？）
- 长期成本如何计算？（需要多长时间的数据？）
- 是否有"过度优化"风险？（过早撤除技能导致失败率上升）

---

## 阶段 3：视觉上下文建模（长期目标）

### WO-S3-301: 技能可视化渲染器
**目标**: 用视觉上下文替代长文本

**交付物**:
- `scripts.v2/visualization/skill_visual_renderer.py` (600 行)
- 单元测试 `tests/test_skill_visual_renderer.py` (20 个测试)
- 支持 3 种渲染模式：flowchart / table / semantic_colors
- 集成到 `compress_context.py`

**验收标准**:
- [ ] `render_skill_as_flowchart(content)` 生成 Mermaid 流程图
- [ ] `render_skill_as_table(content)` 生成 Markdown 表格
- [ ] `render_with_semantic_colors(content)` 语义颜色编码
- [ ] 渲染后 Token 减少 ≥ 20%（对比纯文本）
- [ ] 集成到 `compress_context.py` 上下文压缩时自动调用
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- Mermaid 流程图是否真的比文本更紧凑？（需要实测）
- 语义颜色编码是否有效？（当前模型是否支持？）
- 渲染开销是否会抵消 Token 节省？

---

### WO-S3-302: 视觉上下文缓存
**目标**: 缓存渲染结果，避免重复计算

**交付物**:
- `scripts.v2/utils/visual_context_cache.py` (250 行)
- 单元测试 `tests/test_visual_context_cache.py` (10 个测试)
- 缓存目录 `.cache/visual_context/`
- 集成到 `skill_visual_renderer.py`

**验收标准**:
- [ ] `get_cached_visual(skill_id, version)` 获取缓存
- [ ] `cache_visual(skill_id, version, content)` 写入缓存
- [ ] 缓存命中率 ≥ 80%（对于重复技能）
- [ ] 缓存失效机制（技能版本变更时自动失效）
- [ ] 集成到 `skill_visual_renderer.py` 渲染前先查缓存
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 缓存策略是否合理？（LRU？FIFO？）
- 缓存大小是否需要限制？（避免磁盘占用过大）
- 缓存失效机制是否可靠？（如何检测技能版本变更？）

---

### WO-S3-303: 完整课程学习框架
**目标**: 模拟 SKILL0 的三阶段训练

**交付物**:
- `scripts.v2/evolution/curriculum_learning.py` (700 行)
- 单元测试 `tests/test_curriculum_learning.py` (25 个测试)
- 课程配置 `config/curriculum_stages.yaml`
- 集成到 `auto_evolve.py`

**验收标准**:
- [ ] 支持 3 阶段课程：完整技能 → 部分技能 → 零技能
- [ ] 线性衰减预算公式：`M^(s) = ⌈N · (N_S - s) / (N_S - 1)⌉`
- [ ] 有用性驱动的技能过滤（只保留当前策略受益的技能）
- [ ] 阶段切换条件：成功率 ≥ 阈值 且 连续 N 次成功
- [ ] 集成到 `auto_evolve.py` 定期评估（每周一次）
- [ ] 测试覆盖率 ≥ 90%

**批判性检查点**:
- 三阶段划分是否合理？（是否需要更细粒度？）
- 阶段切换条件是否过于严格？（是否会卡在某个阶段？）
- 是否需要"回退机制"？（阶段切换后失败率上升时回退）

---

### WO-S3-304: 阶段 3 集成测试与文档
**目标**: 验证阶段 3 整体效果

**交付物**:
- 集成测试 `tests/integration/test_stage3_integration.py` (30 个测试)
- 性能基准测试 `benchmarks/stage3_benchmark.py`
- 更新 `SKILL.md` 阶段 3 使用说明
- 生成 `STAGE3_REPORT.md` 效果报告

**验收标准**:
- [ ] 端到端测试：视觉渲染 → 缓存 → 课程学习
- [ ] Token 开销再减少 ≥ 20%（对比阶段 2）
- [ ] 接近零样本能力（移除所有技能后成功率 ≥ 70%）
- [ ] 无性能退化（延迟增加 <10%）
- [ ] 文档完整（使用说明 + 效果报告）

**批判性检查点**:
- 零样本能力如何验证？（需要多少测试样本？）
- 是否有"过拟合"风险？（只在训练任务上表现好）
- 是否需要"泛化测试"？（在未见过的任务上测试）

---

## 最终验收（WO-S3-305）

### 全面验收与总结报告
**目标**: 验证整体集成效果，生成总结报告

**交付物**:
- 全面集成测试 `tests/integration/test_full_integration.py` (50 个测试)
- 性能对比报告 `SKILL0_INTEGRATION_FINAL_REPORT.md`
- 更新 `SKILL.md` 完整使用手册
- 更新 `VERSION_COMPARISON.md` 版本对比

**验收标准**:
- [ ] Token 开销减少 ≥ 60%（对比阶段 0）
- [ ] 任务成功率提升 ≥ 10%（对比阶段 0）
- [ ] 系统效率提升 ≥ 2x（对比阶段 0）
- [ ] 长期成本节省 ≥ 50%（对比阶段 0）
- [ ] 所有测试通过（≥ 90% 覆盖率）
- [ ] 文档完整（使用手册 + 对比报告）

**批判性检查点**:
- 是否达到预期目标？（Token ↓60%、成功率 ↑10%、成本 ↓50%）
- 是否有未预见的副作用？（性能退化、稳定性下降）
- 是否需要回滚某些改动？（效果不佳的模块）
- 下一步改进方向是什么？

---

## 执行策略

### 并行执行计划
- **阶段 1**：4 个工单并行执行（预计 1 小时）
- **阶段 2**：4 个工单并行执行（预计 1.5 小时）
- **阶段 3**：4 个工单并行执行（预计 2 小时）
- **验收**：1 个工单串行执行（预计 1 小时）

**总预计时间**: 5.5 小时（并行执行）

---

## 批判性点评机制

### 每个工单完成后
1. **自检清单**：
   - [ ] 是否达到验收标准？
   - [ ] 是否有遗漏的边界情况？
   - [ ] 是否有性能瓶颈？
   - [ ] 是否有代码质量问题？

2. **批判性问题**：
   - 这个模块是否真的必要？
   - 是否有更简单的实现方式？
   - 是否与现有系统重复？
   - 是否会引入新的复杂度？

3. **效果验证**：
   - 用真实任务测试
   - 对比阶段 0 基准
   - 记录性能指标
   - 生成效果报告

---

## 风险缓解

### 关键风险
1. **技能内化风险**: OpenClaw 无法做离线训练
   - **缓解**: 用"掌握度追踪"模拟内化效果
   
2. **视觉建模风险**: 当前模型可能不支持视觉输入
   - **缓解**: 先用结构化文本（表格/流程图）替代
   
3. **课程学习风险**: 动态课程可能导致性能不稳定
   - **缓解**: 先做静态预算管理，积累数据后再引入动态课程

---

## 下一步行动

1. **石头哥确认**: 方案可行性、优先级、时间线
2. **启动子代理**: 并行执行所有工单
3. **实时监控**: 每个工单完成后立即验证
4. **批判性点评**: 边执行边点评，确保质量
5. **最终验收**: 生成总结报告，确认整体效果

---

**状态**: 等待石头哥确认后启动执行
