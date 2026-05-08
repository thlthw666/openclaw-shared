#!/bin/bash
set -e

# WO-003: 核心功能模块
cp scripts/meta_gate.py scripts.v2/core/
cp scripts/route_task.py scripts.v2/lifecycle/
cp scripts/closeout_task.py scripts.v2/lifecycle/
cp scripts/reflect_task.py scripts.v2/lifecycle/
cp scripts/governor_auto_advance.py scripts.v2/lifecycle/auto_advance.py
cp scripts/governor_execution_chain.py scripts.v2/core/orchestrate_execution.py
cp scripts/record_execution.py scripts.v2/core/manage_state.py
cp scripts.new/core/decompose_task.py scripts.v2/core/
cp scripts.new/core/compress_context.py scripts.v2/core/
cp scripts.new/core/optimize_cost.py scripts.v2/core/

# WO-004: 运行时治理模块
cp scripts/governor_runtime_shim.py scripts.v2/runtime/monitoring/runtime_shim.py
cp scripts/runtime_event_bridge.py scripts.v2/runtime/monitoring/event_bridge.py
cp scripts/shadow_metrics.py scripts.v2/runtime/monitoring/
cp scripts/shadow_mode.py scripts.v2/runtime/monitoring/
cp scripts/rtk_router_hook.py scripts.v2/runtime/optimization/router_hook.py
cp scripts/cluster_runtime_skip_families.py scripts.v2/runtime/optimization/skip_families.py
cp scripts/rtk_exec_proxy.py scripts.v2/runtime/optimization/exec_proxy.py
cp scripts/classify_model_chain_faults.py scripts.v2/runtime/diagnostics/classify_model_faults.py
cp scripts/classify_fallback_faults.py scripts.v2/runtime/diagnostics/
cp scripts/classify_delivery_tail_faults.py scripts.v2/runtime/diagnostics/classify_delivery_faults.py

# WO-005: 质量保证模块
cp scripts/governor_acceptance_harness.py scripts.v2/quality/testing/acceptance_harness.py
cp scripts/governor_acceptance_runner.py scripts.v2/quality/testing/acceptance_runner.py
cp scripts/governor_empirical_harness.py scripts.v2/quality/testing/empirical_harness.py
cp scripts/run_template_coverage_harness.py scripts.v2/quality/testing/coverage_harness.py
cp scripts/build_rule_snapshot.py scripts.v2/quality/rules/build_snapshot.py
cp scripts/apply_rule_snapshot.py scripts.v2/quality/rules/apply_snapshot.py
cp scripts/promote_rule_snapshot.py scripts.v2/quality/rules/promote_snapshot.py
cp scripts/release_current_rules.py scripts.v2/quality/rules/release_rules.py
cp scripts/rollback_current_rules.py scripts.v2/quality/rules/rollback_rules.py

# WO-006: 系统集成模块
cp scripts/sync_master_checklist.py scripts.v2/integration/sync/master_checklist.py
cp scripts/sync_master_checklist_context7_model_gateway.py scripts.v2/integration/sync/context7_gateway.py
cp scripts/sync_master_checklist_graphify_lite.py scripts.v2/integration/sync/graphify_lite.py
cp scripts/sync_master_checklist_model_governance.py scripts.v2/integration/sync/model_governance.py
cp scripts/feishu_question_compiler.py scripts.v2/integration/tools/feishu_compiler.py
cp scripts/snip_batch_runner.py scripts.v2/integration/tools/snip_batch.py
cp scripts/snip_apply_runner.py scripts.v2/integration/tools/snip_apply.py
cp scripts/verifier_delegation_runner.py scripts.v2/integration/tools/verifier_delegation.py

# WO-007: 进化学习模块
cp scripts/promote_patterns.py scripts.v2/evolution/
cp scripts/prepare_evolution_writeback.py scripts.v2/evolution/evolution_writeback.py
cp scripts/auto_evolve.py scripts.v2/evolution/

# WO-008: 可视化监控模块
cp scripts/level_a_dashboard.py scripts.v2/visualization/dashboard.py
cp scripts/build_three_dim_metrics.py scripts.v2/visualization/three_dim_metrics.py

# WO-009: 辅助工具模块
cp scripts.new/utils/skill_registry.py scripts.v2/utils/
cp scripts/denoise_reload_events.py scripts.v2/utils/denoise_reload.py

echo "整合完成"
