# Governor Empirical Harness 设计草案

## 目标
把 Governor 的 runtime / skill / policy 生效验收，从“unit test + logs”推进到“带 canary 的 empirical harness”。

## 核心问题
当前 Governor 已经有：
- unit test
- dry-run
- patch preview
- live logs

但还缺：
- 平台行为 vs 模型行为的严格区分
- canary-based verification
- discoverability / loading / hook 生效的经验性验收

## 借鉴来源
- `agent-ecosystem/agent-skill-implementation`
- `fast-agent#202`

## 验收维度

### 1. Skill Discoverability
- 当前 session 是否可见 skill
- next-turn 才可见还是 same-turn（明确禁止虚报）

### 2. Hook Activation
- `before_tool_call` 是否触发
- `tool_result_persist` 是否按预期进入 applied / bypassed / skipped

### 3. Runtime Binding
- `createLoopConfigPatch()` 是否生成期望 patchFields
- attachToAgentRunner 是否符合 gate 条件

### 4. Policy Release
- candidate -> next -> promoted -> current 是否形成审计链
- rollback 是否可恢复

## canary 方法
每个维度都尽量不用“模型自述”，而用：
- 唯一 build tag
- 唯一 toolCallId
- 唯一 canary phrase
- 唯一 policy transition event

## 当前最小落地点
先不做完整 harness 框架，先补一个 `governor_empirical_harness.py`：
- 汇总 discoverability / binding / hook / release 4 类证据
- 输出一份单文件验收结果

一句话：

**这不是为了多写测试，而是为了让 Governor 的“真的生效了”不再靠口头解释。**
