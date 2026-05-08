---
description: '超级管理技能。全生命周期任务管理 + 运行时治理 + 质量保证 + 系统集成 + 进化学习。适用于复杂任务（>3步）、多系统协同、长时间运行（>1小时）场景。


  触发场景：用户需要管理、创建、搜索技能时


  关键词：skill、governor'
metadata:
  requires:
    commands:
    - python3
    - bash
name: skill-governor
---



# skill-governor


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


## 参考文档索引

| 文档 | 描述 |
|------|------|
| [核心定位](references/核心定位.md) | [待润色] 核心定位的详细说明 |
| [核心能力（7 大模块）](references/核心能力7-大模块.md) | [待润色] 核心能力（7 大模块）的详细说明 |
| [主入口（governor.py）](references/主入口governorpy.md) | [待润色] 主入口（governor.py）的详细说明 |
| [适用场景](references/适用场景.md) | [待润色] 适用场景的详细说明 |
| [触发词](references/触发词.md) | [待润色] 触发词的详细说明 |
| [预期效果](references/预期效果.md) | [待润色] 预期效果的详细说明 |
| [目录结构](references/目录结构.md) | [待润色] 目录结构的详细说明 |
| [与现有系统的关系](references/与现有系统的关系.md) | [待润色] 与现有系统的关系的详细说明 |
| [下一步](references/下一步.md) | [待润色] 下一步的详细说明 |
| [User-Learned Best Practices & Constraints](references/UserLearned-Best-Practices-Constraints.md) | [待润色] User-Learned Best Practices & Constraints的详细说明 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.

### User Preferences
- 遇到连续 401 Unauthorized / Invalid token 时，优先判定为模型链故障，不误判为代理断线。
- 复杂任务没有 goal/success_criteria/failure_conditions/recommended_path 时，不进入执行。

### Known Fixes & Workarounds
- 长上下文或长任务在 fallback 切到弱模型时，先降载、分段，再决定是否继续执行。
- 复杂任务必须切 checkpoint，完成前必须验证 planned/verified/delivered 三层状态。
- P2: infer_mode ^锚点匹配bug + compress_web_fetch顺序bug已修复
- P3收尾：shadow_metrics/record_execution/shadow_mode 支持 data-dir；新增 RTK×Governor 联合压力实测；install summary 已交付。
- P3后续推进：sessions_history 改为角色分桶+模式归一+计数摘要；负收益样本已转正到 85.59%；新增 governor_preexec_bridge 原型。
- P3继续推进：新增 governor_execution_chain，bridge 决策可写入 ledger，状态进入 execution chain 半接入。
- P3最终推进：downstream_packet 已真实消费 compressed/raw context，状态更新为 execution chain 可运行接入原型。
- P3外层推进：已探测本机 OpenClaw runtime 接点(reply-Dc-Y3T7i.js)，并生成可挂接 governor_runtime_shim packet。
- P3稳健路线推进：已形成 runtime pilot 方案、patch/shim 回退方案与指标验证脚本 validate_runtime_pilot_metrics.py。
- P3 pilot落地准备：已新增 runtime_pilot_patch_helper 与 runtime-pilot-apply-guide，当前 runtime ready_for_pilot_patch=true。
- P3 pilot dry-run 完成：runtime_pilot_patch_dry_run/test 已通过，patch preview 已生成，无 apply blockers。
- 接点重评估：reply bundle 更适合作为 pilot gate；正式 RTK/Governor 逻辑更应挂到 pi-agent-core 的 transformContext/beforeToolCall/afterToolCall。
- 正式承载层原型：已新增 governor_pi_hook_adapter，对齐 transformContext/beforeToolCall/afterToolCall，且本地验证通过。
- Pilot链路原型：已新增 governor_pi_pilot_adapter，验证外层 feature flag + 内层 pi hooks 承载可跑。
- Pilot patch layer：已新增 governor_pi_runtime_bindings，可将 pilot gate + hooks 组装为 AgentLoopConfig patchFields。
- 接线层探明：agent-runner.runtime (line 748/760) 作为外层 gate 注入层，pi-embedded-runner (line 1350/1409/1410/1422) 作为内层 hook 接线层。
- Hook层探明：compact-CMxQKbp-.js 已真实包装 transformContext；pi-tools.before-tool-call-CTG1JUPE.js 已真实包装 beforeToolCall。
- Hook-layer pilot 准备：hook_layer_patch_dry_run/test 通过，compact 与 before-tool-call 两层均 ready_for_hook_layer_pilot_patch=true。
- Workspace plugin 路线落地：rtk-governor-pilot 自检 ready，已补启用说明；第一版真实 pilot 优先推荐启用 workspace plugin 而非直接 patch runtime bundle。

### Custom Instruction Injection

借鉴 Superpowers 的工程纪律：先计划、再执行、先验证、再交付。Governor 的价值不是增加更多技能，而是减少复杂任务中的自由发挥与乱来。
[P2-20260417] RTK P2扩展至read/web_fetch/sessions_history/memory_get/feishu_fetch_doc，benchmark 64.94%。
[P3-20260417] 联合压力实测：5 case，proxy_applied=3，avg_savings_when_applied=68.43%，overall=40.72%，shadow_alignment=0.8。
[P3-next-20260417] sessions_history=-1.69%→85.59%；pre-exec bridge 已能对 find/git status 给出 compressed/raw 决策。
[P3-chain-20260417] execution_chain: find→compressed_context(savings=0.5777), git status→raw_context(savings=0.0).
[P3-downstream-20260417] downstream_packet: find→compressed_context(tokens=701), git status→raw_context(tokens=128).
[P3-runtime-20260417] runtime hookpoints found in reply-Dc-Y3T7i.js; shim packet ready for future outer-runtime integration.
[P3-pilot-20260417] pilot metrics validator ok: bridge_decision=compressed_context, context_tokens_est=701, bridge_savings_rate_est=0.5893.
[P3-patch-ready-20260417] runtime_pilot_patch_helper: ready_for_pilot_patch=true; anchors hit on reply-Dc-Y3T7i.js.
[P3-dryrun-20260417] runtime pilot dry-run ok; preview generated; apply_blockers=[].
[P3-layer-20260417] integration-layer reassessment: prefer pi-agent-core hooks over reply bundle for formal RTK/Governor hosting.
[P3-pi-hook-20260417] pi hook adapter ok: transformContext=0.8559, afterToolCall=0.9292.
[P3-pilot-chain-20260417] pi pilot adapter ok: allowlisted read applied, non-allowlisted sessions_history skipped with observability.
[P3-runtime-bindings-20260417] runtime bindings ok: pilot on -> patchFields(transformContext,beforeToolCall,afterToolCall).
[P3-attachpoints-20260417] attachpoints found: agent-runner.runtime lines 748/760; pi-embedded-runner lines 1350/1409/1410/1422.
[P3-hook-layer-20260417] hook-layer attachpoints found: compact lines 5566/5572/12416; before-tool-call lines 11/17/72.
[P3-hook-dryrun-20260417] compact + before-tool-call hook-layer dry-run ok; preview generated.
[P3-workspace-plugin-20260417] workspace plugin ready: pluginId=rtk-governor-pilot, enabledByDefault=false, status=ready.
[P3-gateway-ops-20260417] Gateway 排障必须先分清 managed/unmanaged、监听 PID 与父子进程；SIGUSR1 热重载后用 build 水印验证插件代码是否真进运行态。
[P3-stats-20260417] token 节省统计改按 applied/bypassed/skipped 三桶分开；find 低收益样本改走 bypass，不再污染 applied 统计。