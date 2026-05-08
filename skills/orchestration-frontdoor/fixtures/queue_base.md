# Task Queue

> Queue-first execution for long tasks. If `Ready` or `In Progress` is non-empty, heartbeat should prefer continuing work over returning `HEARTBEAT_OK`.

## Ready

<!-- Add new long-running tasks here. Keep each item concrete and completion-testable. -->

## In Progress

- [ ] @demo-agent: 方案 B 第十七阶段（回归夹具 / golden cases）
  - Goal: 把 frontdoor 当前关键语义固化成可执行回归样本，降低后续重构回归风险
  - Done: 至少覆盖 noop / error / skip / replace / preview 这 5 类关键行为
  - Blocked: 若夹具成本过高，则先保留最小高价值样本集
  - Reply: 开始时占位；完成后给夹具范围与回归结果
  - Runtime: current-session

## Blocked

<!-- Only place tasks here when they truly require user decision / permission / external recovery. -->

## Done

- [x] baseline marker
