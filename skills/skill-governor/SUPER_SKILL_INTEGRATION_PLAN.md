# Skill-Governor 超级管理技能 - 整合方案

**定位**: 超级管理技能（不是简单的入口层）  
**原则**: 有用就整合优化，不直接删除

---

## 一、现有功能全景（66 个脚本）

| 分类 | 数量 | 代表脚本 | 核心价值 |
|------|------|---------|---------|
| **运行时劫持** | 18 | rtk_router_hook.py, governor_runtime_shim.py | 运行时监控、性能优化、故障拦截 |
| **任务管理** | 7 | closeout_task.py, route_task.py, reflect_task.py | 任务生命周期管理、反思进化 |
| **测试验收** | 7 | governor_acceptance_harness.py, smoke tests | 质量保证、回归测试 |
| **同步检查** | 6 | sync_master_checklist_*.py | 多系统状态同步、一致性检查 |
| **规则管理** | 5 | build_rule_snapshot.py, release_current_rules.py | 规则版本管理、灰度发布 |
| **监控指标** | 4 | shadow_metrics.py, level_a_dashboard.py | 性能监控、可视化仪表盘 |
| **工具辅助** | 4 | feishu_question_compiler.py, snip_batch_runner.py | 跨系统集成、批量操作 |
| **故障诊断** | 3 | classify_*_faults.py | 故障分类、根因分析 |
| **执行编排** | 3 | governor_execution_chain.py, runtime_dispatcher.py | 任务调度、执行流程 |
| **进化学习** | 2 | prepare_evolution_writeback.py, promote_patterns.py | 模式识别、自动进化 |
| **路由调度** | 1 | meta_gate.py | 任务接入判断 |
| **其他** | 6 | auto_evolve.py, governor_auto_advance.py | 自动化能力 |

---

## 二、超级管理技能架构（MECE 重构）

### 第一层：任务生命周期管理（Task Lifecycle）

#### 1.1 任务接入（Intake）
**保留脚本**:
- `meta_gate.py` - 任务接入判断
- `route_task.py` - 任务路由

**新增能力**:
- 预估 Token / 成本 / 时长
- 自动选择执行策略（direct / governor / long-task）

#### 1.2 任务分解（Decomposition）
**新增脚本**:
- `decompose_task.py` - 任务分解为工单

**整合能力**:
- 从 `governor_execution_chain.py` 提取分解逻辑
- 支持多种分解策略（顺序 / 并行 / 依赖图）

#### 1.3 任务执行（Execution）
**保留脚本**:
- `governor_execution_chain.py` - 执行链编排
- `runtime_dispatcher.py` - 运行时调度
- `record_execution.py` - 执行记录

**整合能力**:
- 从 `governor_auto_advance.py` 提取自动推进逻辑
- 从 `governor_exec_adapter.py` 提取适配器模式

#### 1.4 任务收尾（Closeout）
**保留脚本**:
- `closeout_task.py` - 任务收尾
- `reflect_task.py` - 任务反思

**整合能力**:
- 从 `prepare_evolution_writeback.py` 提取经验写回逻辑

---

### 第二层：运行时治理（Runtime Governance）

#### 2.1 运行时监控（Runtime Monitoring）
**保留脚本**:
- `governor_runtime_shim.py` - 运行时垫片
- `runtime_event_bridge.py` - 事件桥接
- `shadow_metrics.py` - 影子指标
- `shadow_mode.py` - 影子模式

**整合能力**:
- 从 `rtk_exec_proxy.py` 提取执行代理逻辑
- 从 `benchmark_rtk_proxy.py` 提取性能基准

**价值**:
- 实时监控任务执行
- 性能瓶颈识别
- 异常提前预警

#### 2.2 运行时优化（Runtime Optimization）
**保留脚本**:
- `rtk_router_hook.py` - 路由劫持（用于智能路由）
- `cluster_runtime_skip_families.py` - 跳过族群聚类

**整合能力**:
- Token 压缩（checkpoint 压缩）
- 模型降级（成本优化）
- 批量调用（减少 API 调用次数）

**价值**:
- 减少 60% Token 消耗
- 减少 60% 成本
- 提升执行效率

#### 2.3 运行时诊断（Runtime Diagnostics）
**保留脚本**:
- `classify_model_chain_faults.py` - 模型链故障分类
- `classify_fallback_faults.py` - Fallback 故障分类
- `classify_delivery_tail_faults.py` - 交付尾部故障分类

**整合能力**:
- 自动故障分类
- 根因分析
- 修复建议

**价值**:
- 快速定位问题
- 减少人工排查时间
- 积累故障知识库

---

### 第三层：质量保证（Quality Assurance）

#### 3.1 测试验收（Testing & Acceptance）
**保留脚本**:
- `governor_acceptance_harness.py` - 验收测试框架
- `governor_acceptance_runner.py` - 验收测试运行器
- `governor_empirical_harness.py` - 经验测试框架
- `run_template_coverage_harness.py` - 模板覆盖测试

**整合能力**:
- 从 `governor_2_2_smoke.py` 等提取冒烟测试
- 从 `governor_longtask_*_smoke.py` 提取长任务集成测试

**价值**:
- 自动化回归测试
- 质量门禁
- 防止功能退化

#### 3.2 规则管理（Rule Management）
**保留脚本**:
- `build_rule_snapshot.py` - 构建规则快照
- `apply_rule_snapshot.py` - 应用规则快照
- `promote_rule_snapshot.py` - 晋升规则快照
- `release_current_rules.py` - 发布当前规则
- `rollback_current_rules.py` - 回滚规则

**价值**:
- 规则版本管理
- 灰度发布
- 快速回滚

---

### 第四层：系统集成（System Integration）

#### 4.1 多系统同步（Multi-System Sync）
**保留脚本**:
- `sync_master_checklist.py` - 主检查清单同步
- `sync_master_checklist_2_1.py` - 2.1 版本同步
- `sync_master_checklist_2_2.py` - 2.2 版本同步
- `sync_master_checklist_context7_model_gateway.py` - Context7 + Model Gateway 同步
- `sync_master_checklist_graphify_lite.py` - Graphify Lite 同步
- `sync_master_checklist_model_governance.py` - Model Governance 同步

**整合能力**:
- 统一同步框架
- 版本兼容性检查
- 状态一致性保证

**价值**:
- 多系统协同
- 避免状态不一致
- 自动化运维

#### 4.2 工具集成（Tool Integration）
**保留脚本**:
- `feishu_question_compiler.py` - 飞书问题编译器
- `snip_batch_runner.py` - 批量代码片段运行器
- `snip_apply_runner.py` - 代码片段应用运行器
- `verifier_delegation_runner.py` - 验证器委托运行器

**价值**:
- 跨系统集成
- 批量操作
- 自动化工作流

---

### 第五层：进化学习（Evolution & Learning）

#### 5.1 模式识别（Pattern Recognition）
**保留脚本**:
- `promote_patterns.py` - 模式晋升

**整合能力**:
- 从 `reflect_task.py` 提取反思逻辑
- 从 `auto_evolve.py` 提取自动进化逻辑

**价值**:
- 自动识别成功模式
- 沉淀最佳实践
- 持续优化

#### 5.2 知识写回（Knowledge Writeback）
**保留脚本**:
- `prepare_evolution_writeback.py` - 准备进化写回

**整合能力**:
- 写入 MEMORY.md
- 写入 shared-memory/
- 写入 Dinox 知识库

**价值**:
- 知识积累
- 跨代理共享
- 持续进化

---

### 第六层：可视化监控（Visualization & Monitoring）

#### 6.1 仪表盘（Dashboard）
**保留脚本**:
- `level_a_dashboard.py` - A 级仪表盘
- `build_three_dim_metrics.py` - 三维指标构建

**价值**:
- 实时监控
- 性能可视化
- 决策支持

---

## 三、整合后的目录结构

```
skill-governor/
├── core/                           # 核心功能（6 个）
│   ├── meta_gate.py               # 任务接入
│   ├── decompose_task.py          # 任务分解
│   ├── orchestrate_execution.py   # 执行编排
│   ├── compress_context.py        # Token 压缩
│   ├── optimize_cost.py           # 成本优化
│   └── manage_state.py            # 状态管理
│
├── runtime/                        # 运行时治理（10 个）
│   ├── monitoring/
│   │   ├── runtime_shim.py        # 运行时垫片
│   │   ├── event_bridge.py        # 事件桥接
│   │   ├── shadow_metrics.py      # 影子指标
│   │   └── shadow_mode.py         # 影子模式
│   ├── optimization/
│   │   ├── router_hook.py         # 路由劫持
│   │   ├── skip_families.py       # 跳过族群
│   │   └── exec_proxy.py          # 执行代理
│   └── diagnostics/
│       ├── classify_model_faults.py
│       ├── classify_fallback_faults.py
│       └── classify_delivery_faults.py
│
├── quality/                        # 质量保证（9 个）
│   ├── testing/
│   │   ├── acceptance_harness.py
│   │   ├── acceptance_runner.py
│   │   ├── empirical_harness.py
│   │   └── coverage_harness.py
│   └── rules/
│       ├── build_snapshot.py
│       ├── apply_snapshot.py
│       ├── promote_snapshot.py
│       ├── release_rules.py
│       └── rollback_rules.py
│
├── integration/                    # 系统集成（10 个）
│   ├── sync/
│   │   ├── master_checklist.py
│   │   ├── context7_gateway.py
│   │   ├── graphify_lite.py
│   │   └── model_governance.py
│   └── tools/
│       ├── feishu_compiler.py
│       ├── snip_batch.py
│       ├── snip_apply.py
│       └── verifier_delegation.py
│
├── evolution/                      # 进化学习（3 个）
│   ├── promote_patterns.py
│   ├── evolution_writeback.py
│   └── auto_evolve.py
│
├── visualization/                  # 可视化监控（2 个）
│   ├── dashboard.py
│   └── three_dim_metrics.py
│
├── lifecycle/                      # 任务生命周期（4 个）
│   ├── route_task.py
│   ├── closeout_task.py
│   ├── reflect_task.py
│   └── auto_advance.py
│
└── utils/                          # 工具辅助（2 个）
    ├── skill_registry.py
    └── denoise_reload.py
```

**总计**: 46 个脚本（从 66 个精简 30%，保留核心价值）

---

## 四、整合策略（不删除，优化合并）

### 策略 1: 同类合并
- 12 个 `sync_master_checklist_*.py` → 4 个（按系统分类）
- 3 个 `classify_*_faults.py` → 保留（各有专门用途）
- 7 个测试脚本 → 4 个（合并冒烟测试）

### 策略 2: 功能提取
- 从 `governor_execution_chain.py` 提取分解逻辑 → `decompose_task.py`
- 从 `rtk_exec_proxy.py` 提取代理逻辑 → `runtime/optimization/exec_proxy.py`
- 从 `auto_evolve.py` 提取进化逻辑 → `evolution/auto_evolve.py`

### 策略 3: 模块化重组
- 运行时相关 → `runtime/` 目录
- 质量保证相关 → `quality/` 目录
- 系统集成相关 → `integration/` 目录

---

## 五、核心价值保留

| 功能 | 原脚本数 | 整合后 | 保留价值 |
|------|---------|-------|---------|
| 运行时治理 | 18 | 10 | 监控、优化、诊断 |
| 任务管理 | 7 | 4 | 生命周期管理 |
| 质量保证 | 12 | 9 | 测试、规则管理 |
| 系统集成 | 10 | 10 | 多系统协同 |
| 进化学习 | 2 | 3 | 模式识别、知识积累 |
| 可视化 | 4 | 2 | 仪表盘、指标 |
| 核心功能 | 0 | 6 | 任务分解、Token 压缩、成本优化 |

---

## 六、与用户需求对齐

| 用户需求 | 实现方式 | 涉及模块 |
|---------|---------|---------|
| >3 步任务统一入口 | `core/meta_gate.py` + `lifecycle/route_task.py` | core + lifecycle |
| Token 压缩 | `core/compress_context.py` + `runtime/optimization/` | core + runtime |
| 工单分解 + 全流程推进 | `core/decompose_task.py` + `core/orchestrate_execution.py` + `lifecycle/auto_advance.py` | core + lifecycle |
| 自动智能运行 8 小时 | `lifecycle/auto_advance.py` + `runtime/monitoring/` | lifecycle + runtime |
| 节省费用 | `core/optimize_cost.py` + `runtime/optimization/` | core + runtime |
| 运行时监控 | `runtime/monitoring/` | runtime |
| 故障诊断 | `runtime/diagnostics/` | runtime |
| 质量保证 | `quality/` | quality |
| 系统集成 | `integration/` | integration |
| 进化学习 | `evolution/` | evolution |

---

## 七、下一步执行计划

1. ✅ 分析现有 66 个脚本功能
2. ⏳ 按模块重组目录结构
3. ⏳ 合并同类脚本（12 个 sync → 4 个）
4. ⏳ 提取核心逻辑到新脚本
5. ⏳ 更新 SKILL.md（超级管理技能定位）
6. ⏳ 测试整合后的功能
7. ⏳ 生产环境试运行

---

**定位**: 超级管理技能（全生命周期 + 运行时治理 + 质量保证 + 系统集成 + 进化学习）  
**原则**: 有用就整合优化，不直接删除  
**目标**: 从 66 个脚本优化到 46 个（精简 30%，保留核心价值）
