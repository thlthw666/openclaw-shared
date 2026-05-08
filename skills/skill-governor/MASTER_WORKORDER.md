# Skill-Governor 超级管理技能整合总工单

**执行时间**: 2026-04-21  
**执行人**: general-agent（汤子）  
**目标**: 一次性完成 66 个脚本 → 46 个脚本的整合重组

---

## 工单总览

| 工单 ID | 任务 | 预估时间 | 状态 |
|---------|------|---------|------|
| WO-001 | 备份现有脚本 | 5 分钟 | ⏳ 待执行 |
| WO-002 | 创建新目录结构 | 5 分钟 | ⏳ 待执行 |
| WO-003 | 整合核心功能模块（10 个脚本） | 30 分钟 | ⏳ 待执行 |
| WO-004 | 整合运行时治理模块（10 个脚本） | 30 分钟 | ⏳ 待执行 |
| WO-005 | 整合质量保证模块（9 个脚本） | 20 分钟 | ⏳ 待执行 |
| WO-006 | 整合系统集成模块（8 个脚本） | 20 分钟 | ⏳ 待执行 |
| WO-007 | 整合进化学习模块（3 个脚本） | 10 分钟 | ⏳ 待执行 |
| WO-008 | 整合可视化监控模块（2 个脚本） | 10 分钟 | ⏳ 待执行 |
| WO-009 | 整合辅助工具模块（2 个脚本） | 10 分钟 | ⏳ 待执行 |
| WO-010 | 创建主入口脚本 | 15 分钟 | ⏳ 待执行 |
| WO-011 | 更新 SKILL.md | 20 分钟 | ⏳ 待执行 |
| WO-012 | 测试所有模块 | 30 分钟 | ⏳ 待执行 |
| WO-013 | 生成使用文档 | 20 分钟 | ⏳ 待执行 |
| WO-014 | 清理旧脚本 | 10 分钟 | ⏳ 待执行 |

**总预估时间**: 3.5 小时

---

## WO-001: 备份现有脚本

### 目标
备份现有 66 个脚本，确保可回滚

### 执行步骤
```bash
cd /root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor
tar -czf scripts.backup-full-$(date +%Y%m%d-%H%M%S).tar.gz scripts/
```

### 验收标准
- ✅ 备份文件存在
- ✅ 备份文件大小 > 80KB

---

## WO-002: 创建新目录结构

### 目标
创建 7 个模块目录

### 执行步骤
```bash
cd /root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor
mkdir -p scripts.v2/{core,runtime/{monitoring,optimization,diagnostics},quality/{testing,rules},integration/{sync,tools},evolution,visualization,lifecycle,utils}
```

### 验收标准
- ✅ 所有目录创建成功
- ✅ 目录结构符合设计

---

## WO-003: 整合核心功能模块（10 个脚本）

### 目标
整合核心功能模块

### 脚本清单
1. `core/meta_gate.py` - 任务接入判断（保留现有 + 增强）
2. `core/decompose_task.py` - 任务分解（新增）
3. `core/orchestrate_execution.py` - 执行编排（从 governor_execution_chain.py 提取）
4. `core/compress_context.py` - Token 压缩（新增）
5. `core/optimize_cost.py` - 成本优化（新增）
6. `core/manage_state.py` - 状态管理（从 record_execution.py 提取）
7. `lifecycle/route_task.py` - 任务路由（保留现有）
8. `lifecycle/closeout_task.py` - 任务收尾（保留现有）
9. `lifecycle/reflect_task.py` - 任务反思（保留现有）
10. `lifecycle/auto_advance.py` - 自动推进（从 governor_auto_advance.py 重命名）

### 执行步骤
```bash
# 1. 复制保留的脚本
cp scripts/meta_gate.py scripts.v2/core/
cp scripts/route_task.py scripts.v2/lifecycle/
cp scripts/closeout_task.py scripts.v2/lifecycle/
cp scripts/reflect_task.py scripts.v2/lifecycle/
cp scripts/governor_auto_advance.py scripts.v2/lifecycle/auto_advance.py

# 2. 提取改造的脚本
cp scripts/governor_execution_chain.py scripts.v2/core/orchestrate_execution.py
cp scripts/record_execution.py scripts.v2/core/manage_state.py

# 3. 创建新脚本（已在 scripts.new/ 中）
cp scripts.new/core/decompose_task.py scripts.v2/core/
cp scripts.new/core/compress_context.py scripts.v2/core/
cp scripts.new/core/optimize_cost.py scripts.v2/core/
```

### 验收标准
- ✅ 10 个脚本全部就位
- ✅ 每个脚本可独立运行
- ✅ 脚本间依赖关系正确

---

## WO-004: 整合运行时治理模块（10 个脚本）

### 目标
整合运行时监控、优化、诊断

### 脚本清单

#### 监控（4 个）
1. `runtime/monitoring/runtime_shim.py` - 运行时垫片（从 governor_runtime_shim.py 重命名）
2. `runtime/monitoring/event_bridge.py` - 事件桥接（从 runtime_event_bridge.py 重命名）
3. `runtime/monitoring/shadow_metrics.py` - 影子指标（保留现有）
4. `runtime/monitoring/shadow_mode.py` - 影子模式（保留现有）

#### 优化（3 个）
5. `runtime/optimization/router_hook.py` - 路由劫持（从 rtk_router_hook.py 重命名）
6. `runtime/optimization/skip_families.py` - 跳过族群（从 cluster_runtime_skip_families.py 重命名）
7. `runtime/optimization/exec_proxy.py` - 执行代理（从 rtk_exec_proxy.py 重命名）

#### 诊断（3 个）
8. `runtime/diagnostics/classify_model_faults.py` - 模型链故障（从 classify_model_chain_faults.py 重命名）
9. `runtime/diagnostics/classify_fallback_faults.py` - Fallback 故障（保留现有）
10. `runtime/diagnostics/classify_delivery_faults.py` - 交付尾部故障（从 classify_delivery_tail_faults.py 重命名）

### 执行步骤
```bash
# 监控
cp scripts/governor_runtime_shim.py scripts.v2/runtime/monitoring/runtime_shim.py
cp scripts/runtime_event_bridge.py scripts.v2/runtime/monitoring/event_bridge.py
cp scripts/shadow_metrics.py scripts.v2/runtime/monitoring/
cp scripts/shadow_mode.py scripts.v2/runtime/monitoring/

# 优化
cp scripts/rtk_router_hook.py scripts.v2/runtime/optimization/router_hook.py
cp scripts/cluster_runtime_skip_families.py scripts.v2/runtime/optimization/skip_families.py
cp scripts/rtk_exec_proxy.py scripts.v2/runtime/optimization/exec_proxy.py

# 诊断
cp scripts/classify_model_chain_faults.py scripts.v2/runtime/diagnostics/classify_model_faults.py
cp scripts/classify_fallback_faults.py scripts.v2/runtime/diagnostics/
cp scripts/classify_delivery_tail_faults.py scripts.v2/runtime/diagnostics/classify_delivery_faults.py
```

### 验收标准
- ✅ 10 个脚本全部就位
- ✅ 监控脚本可正常收集指标
- ✅ 优化脚本可正常劫持路由
- ✅ 诊断脚本可正常分类故障

---

## WO-005: 整合质量保证模块（9 个脚本）

### 目标
整合测试验收和规则管理

### 脚本清单

#### 测试（4 个）
1. `quality/testing/acceptance_harness.py` - 验收测试框架（从 governor_acceptance_harness.py 重命名）
2. `quality/testing/acceptance_runner.py` - 验收测试运行器（从 governor_acceptance_runner.py 重命名）
3. `quality/testing/empirical_harness.py` - 经验测试框架（从 governor_empirical_harness.py 重命名）
4. `quality/testing/coverage_harness.py` - 模板覆盖测试（从 run_template_coverage_harness.py 重命名）

#### 规则（5 个）
5. `quality/rules/build_snapshot.py` - 构建规则快照（从 build_rule_snapshot.py 重命名）
6. `quality/rules/apply_snapshot.py` - 应用规则快照（从 apply_rule_snapshot.py 重命名）
7. `quality/rules/promote_snapshot.py` - 晋升规则快照（从 promote_rule_snapshot.py 重命名）
8. `quality/rules/release_rules.py` - 发布当前规则（从 release_current_rules.py 重命名）
9. `quality/rules/rollback_rules.py` - 回滚规则（从 rollback_current_rules.py 重命名）

### 执行步骤
```bash
# 测试
cp scripts/governor_acceptance_harness.py scripts.v2/quality/testing/acceptance_harness.py
cp scripts/governor_acceptance_runner.py scripts.v2/quality/testing/acceptance_runner.py
cp scripts/governor_empirical_harness.py scripts.v2/quality/testing/empirical_harness.py
cp scripts/run_template_coverage_harness.py scripts.v2/quality/testing/coverage_harness.py

# 规则
cp scripts/build_rule_snapshot.py scripts.v2/quality/rules/build_snapshot.py
cp scripts/apply_rule_snapshot.py scripts.v2/quality/rules/apply_snapshot.py
cp scripts/promote_rule_snapshot.py scripts.v2/quality/rules/promote_snapshot.py
cp scripts/release_current_rules.py scripts.v2/quality/rules/release_rules.py
cp scripts/rollback_current_rules.py scripts.v2/quality/rules/rollback_rules.py
```

### 验收标准
- ✅ 9 个脚本全部就位
- ✅ 测试框架可正常运行
- ✅ 规则管理可正常快照/发布/回滚

---

## WO-006: 整合系统集成模块（8 个脚本）

### 目标
整合多系统同步和工具集成

### 脚本清单

#### 同步（4 个）
1. `integration/sync/master_checklist.py` - 主检查清单同步（从 sync_master_checklist.py 重命名）
2. `integration/sync/context7_gateway.py` - Context7 + Gateway（从 sync_master_checklist_context7_model_gateway.py 重命名）
3. `integration/sync/graphify_lite.py` - Graphify Lite（从 sync_master_checklist_graphify_lite.py 重命名）
4. `integration/sync/model_governance.py` - Model Governance（从 sync_master_checklist_model_governance.py 重命名）

#### 工具（4 个）
5. `integration/tools/feishu_compiler.py` - 飞书问题编译器（从 feishu_question_compiler.py 重命名）
6. `integration/tools/snip_batch.py` - 批量代码片段（从 snip_batch_runner.py 重命名）
7. `integration/tools/snip_apply.py` - 代码片段应用（从 snip_apply_runner.py 重命名）
8. `integration/tools/verifier_delegation.py` - 验证器委托（从 verifier_delegation_runner.py 重命名）

### 执行步骤
```bash
# 同步
cp scripts/sync_master_checklist.py scripts.v2/integration/sync/master_checklist.py
cp scripts/sync_master_checklist_context7_model_gateway.py scripts.v2/integration/sync/context7_gateway.py
cp scripts/sync_master_checklist_graphify_lite.py scripts.v2/integration/sync/graphify_lite.py
cp scripts/sync_master_checklist_model_governance.py scripts.v2/integration/sync/model_governance.py

# 工具
cp scripts/feishu_question_compiler.py scripts.v2/integration/tools/feishu_compiler.py
cp scripts/snip_batch_runner.py scripts.v2/integration/tools/snip_batch.py
cp scripts/snip_apply_runner.py scripts.v2/integration/tools/snip_apply.py
cp scripts/verifier_delegation_runner.py scripts.v2/integration/tools/verifier_delegation.py
```

### 验收标准
- ✅ 8 个脚本全部就位
- ✅ 同步脚本可正常同步多系统状态
- ✅ 工具脚本可正常集成外部工具

---

## WO-007: 整合进化学习模块（3 个脚本）

### 目标
整合模式识别和知识写回

### 脚本清单
1. `evolution/promote_patterns.py` - 模式晋升（保留现有）
2. `evolution/evolution_writeback.py` - 进化写回（从 prepare_evolution_writeback.py 重命名）
3. `evolution/auto_evolve.py` - 自动进化（保留现有）

### 执行步骤
```bash
cp scripts/promote_patterns.py scripts.v2/evolution/
cp scripts/prepare_evolution_writeback.py scripts.v2/evolution/evolution_writeback.py
cp scripts/auto_evolve.py scripts.v2/evolution/
```

### 验收标准
- ✅ 3 个脚本全部就位
- ✅ 模式识别可正常运行
- ✅ 知识写回可正常写入

---

## WO-008: 整合可视化监控模块（2 个脚本）

### 目标
整合仪表盘和三维指标

### 脚本清单
1. `visualization/dashboard.py` - A 级仪表盘（从 level_a_dashboard.py 重命名）
2. `visualization/three_dim_metrics.py` - 三维指标构建（从 build_three_dim_metrics.py 重命名）

### 执行步骤
```bash
cp scripts/level_a_dashboard.py scripts.v2/visualization/dashboard.py
cp scripts/build_three_dim_metrics.py scripts.v2/visualization/three_dim_metrics.py
```

### 验收标准
- ✅ 2 个脚本全部就位
- ✅ 仪表盘可正常显示
- ✅ 三维指标可正常构建

---

## WO-009: 整合辅助工具模块（2 个脚本）

### 目标
整合技能注册表和噪声去除

### 脚本清单
1. `utils/skill_registry.py` - 技能注册表（从 scripts.new/ 复制）
2. `utils/denoise_reload.py` - 噪声去除（从 denoise_reload_events.py 重命名）

### 执行步骤
```bash
cp scripts.new/utils/skill_registry.py scripts.v2/utils/
cp scripts/denoise_reload_events.py scripts.v2/utils/denoise_reload.py
```

### 验收标准
- ✅ 2 个脚本全部就位
- ✅ 技能注册表可正常查询
- ✅ 噪声去除可正常运行

---

## WO-010: 创建主入口脚本

### 目标
创建统一的主入口脚本

### 脚本清单
1. `governor.py` - 主入口（完整流程调度）

### 执行步骤
```bash
# 创建主入口脚本（整合所有模块）
cat > scripts.v2/governor.py << 'EOF'
#!/usr/bin/env python3
"""
Skill Governor - 超级管理技能主入口
"""
import sys
import json
import argparse
from pathlib import Path

# 模块路径
CORE = Path(__file__).parent / "core"
LIFECYCLE = Path(__file__).parent / "lifecycle"
RUNTIME = Path(__file__).parent / "runtime"
QUALITY = Path(__file__).parent / "quality"
INTEGRATION = Path(__file__).parent / "integration"
EVOLUTION = Path(__file__).parent / "evolution"
VISUALIZATION = Path(__file__).parent / "visualization"
UTILS = Path(__file__).parent / "utils"

def main():
    parser = argparse.ArgumentParser(description="Skill Governor - 超级管理技能")
    parser.add_argument("--task", required=True, help="任务描述")
    parser.add_argument("--mode", choices=["full", "core", "runtime", "quality"], default="full", help="运行模式")
    parser.add_argument("--dry-run", action="store_true", help="预览模式")
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("Skill Governor - 超级管理技能")
    print("=" * 80)
    print(f"任务: {args.task}")
    print(f"模式: {args.mode}")
    print(f"预览: {args.dry_run}")
    print("=" * 80)
    
    # TODO: 实现完整流程
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
EOF

chmod +x scripts.v2/governor.py
```

### 验收标准
- ✅ 主入口脚本创建成功
- ✅ 可正常解析参数
- ✅ 可调用各模块

---

## WO-011: 更新 SKILL.md

### 目标
更新 SKILL.md，反映超级管理技能定位

### 执行步骤
```bash
# 生成新的 SKILL.md（基于 SUPER_SKILL_INTEGRATION_PLAN.md）
```

### 验收标准
- ✅ SKILL.md 更新完成
- ✅ 包含所有 7 个模块说明
- ✅ 包含使用示例
- ✅ 包含触发词

---

## WO-012: 测试所有模块

### 目标
测试所有 46 个脚本

### 执行步骤
```bash
# 创建测试脚本
cat > scripts.v2/test_all.sh << 'EOF'
#!/bin/bash
echo "测试所有模块..."

# 测试核心功能
python3 core/meta_gate.py --task "测试任务" --json
python3 core/decompose_task.py --task "测试任务" --steps 3 --json

# 测试运行时监控
python3 runtime/monitoring/shadow_metrics.py --help

# 测试质量保证
python3 quality/testing/acceptance_harness.py --help

# 测试系统集成
python3 integration/sync/master_checklist.py --help

# 测试进化学习
python3 evolution/promote_patterns.py --help

# 测试可视化
python3 visualization/dashboard.py --help

# 测试辅助工具
python3 utils/skill_registry.py --action list

echo "所有测试完成"
EOF

chmod +x scripts.v2/test_all.sh
bash scripts.v2/test_all.sh
```

### 验收标准
- ✅ 所有脚本可正常运行
- ✅ 无语法错误
- ✅ 无依赖缺失

---

## WO-013: 生成使用文档

### 目标
生成完整的使用文档

### 文档清单
1. `README.md` - 快速开始
2. `MODULES.md` - 模块说明
3. `EXAMPLES.md` - 使用示例
4. `API.md` - API 文档

### 验收标准
- ✅ 4 个文档全部生成
- ✅ 文档内容完整
- ✅ 示例可运行

---

## WO-014: 清理旧脚本

### 目标
清理旧脚本目录

### 执行步骤
```bash
# 重命名旧脚本目录
mv scripts scripts.old

# 启用新脚本目录
mv scripts.v2 scripts

# 验证
ls -la scripts/
```

### 验收标准
- ✅ 旧脚本目录已重命名
- ✅ 新脚本目录已启用
- ✅ 所有脚本可正常访问

---

## 执行计划

### 阶段 1: 准备（10 分钟）
- WO-001: 备份现有脚本
- WO-002: 创建新目录结构

### 阶段 2: 整合（2 小时）
- WO-003: 整合核心功能模块
- WO-004: 整合运行时治理模块
- WO-005: 整合质量保证模块
- WO-006: 整合系统集成模块
- WO-007: 整合进化学习模块
- WO-008: 整合可视化监控模块
- WO-009: 整合辅助工具模块

### 阶段 3: 完善（1 小时）
- WO-010: 创建主入口脚本
- WO-011: 更新 SKILL.md
- WO-012: 测试所有模块
- WO-013: 生成使用文档

### 阶段 4: 收尾（10 分钟）
- WO-014: 清理旧脚本

---

## 风险与应对

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|---------|
| 脚本依赖缺失 | 中 | 高 | 提前检查依赖，准备 requirements.txt |
| 路径引用错误 | 高 | 中 | 统一使用相对路径，测试所有脚本 |
| 功能回归 | 中 | 高 | 完整测试，保留旧脚本备份 |
| 文档不完整 | 低 | 中 | 按模板生成，逐一检查 |

---

## 验收标准（总）

1. ✅ 所有 46 个脚本就位
2. ✅ 所有脚本可独立运行
3. ✅ 主入口脚本可调用所有模块
4. ✅ SKILL.md 更新完成
5. ✅ 使用文档完整
6. ✅ 测试全部通过
7. ✅ 旧脚本已备份
8. ✅ 新脚本已启用

---

**准备开始执行，请确认！**
