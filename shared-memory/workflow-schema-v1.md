# OpenClaw Multi-Agent Workflow Schema v2 (Engineering Hardened)

## 0. 复杂任务最小字段（Task-Level Required Fields）

当任务满足以下任一条件时，视为复杂任务，必须先显式补齐任务级字段，再进入 fixed nodes：

- 预计 >5 次工具调用
- 涉及 2 个及以上执行节点 / 子代理 / 外部来源
- 存在明确验收回合
- 需要多轮改稿 / 多轮分析 / 多轮交付回收

### 必填字段
- `goal`：任务目标
- `success_criteria`：成功标准（必须可核验）
- `failure_conditions`：失败条件 / 不可接受结果
- `decision_owner`：最终拍板者（默认主代理）
- `execution_coordinator`：执行协调者（Deputy；默认主代理，可下放）
- `evidence_required`：验收所需证据（日志、链接、文件、回执、结构化摘要）

### 最小执行顺序
1. 先定义 `goal`
2. 先定义 `success_criteria`
3. 再定义 `failure_conditions`
4. 明确 `decision_owner` 与 `execution_coordinator`
5. 然后才进入固定节点与实际执行

### 最小验收口径
主代理在宣告完成前，必须逐条回答：
- `goal` 是否完成？
- `success_criteria` 是否逐条满足？
- `failure_conditions` 是否触发？
- `evidence_required` 是否齐备？

若以上任一项无法明确回答，不得直接宣告完成。

## 1. 强制节点 (Fixed Nodes)
每个复杂任务必须显式包含以下工程卡点：

### 0️⃣ RECON_NODE (资产侦察)
- **触发**：任务启动第一步。
- **动作**：调用 `python3 scripts/recon.py`。
- **目标**：更新 `ACTIVE-ASSETS.md`，确立当前可调度的 Skill 和 Script。

### ⏹️ SNAPSHOT_HOOK (状态快照)
- **触发**：每个 `fixed_nodes` 完成后。
- **动作**：调用 `python3 scripts/snapshot.py`。
- **目标**：持久化当前意图与资产，防止上下文丢失。

### 🛡️ RED_TEAM_NODE (对抗验证)
- **触发**：`delivery` 之前。
- **动作**：调用 `python3 scripts/adversary.py`。
- **目标**：执行反向质量审计，捕捉占位符、空值或未完成逻辑。

## 2. 验收标准 (Success Criteria)
- 必须有成功的侦察记录。
- 必须通过对抗性验证，不允许出现 [TODO] 或 <TBD>。
