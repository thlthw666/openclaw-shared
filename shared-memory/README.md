# shared-memory

跨 Agent 共享记忆层（去敏后的共识层）。

## 设计目标
- 放跨 Agent 都需要复用的稳定规则与决策。
- 不放私密原文，不放高噪声过程日志。

## 推荐文件
- `global-decisions.md`：系统级决策与策略基线。
- `tooling-facts.md`：工具能力、限制、兼容性结论。
- `handoff.md`：跨 Agent 交接要点。

## 生命周期
- 共享层默认偏向 P1/P2（稳定信息），P0 信息应先在本地沉淀再晋升。
