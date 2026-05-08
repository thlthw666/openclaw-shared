# 6 代理知识治理基线 rollout checklist

状态：active
日期：2026-04-19

| Agent | 读取共享基线 | packet-first | 不直写 canonical | Query 回流 | lint/review | 状态 |
|---|---:|---:|---:|---:|---:|---|
| general-agent | yes | yes | yes | yes | partial | 第二层部分接入 |
| cognitive-agent | yes | yes | yes | yes | partial | 第二层部分接入 |
| tech-explorer-agent | yes | yes | yes | yes | yes | 已验证通过 |
| stock-analyst-agent | yes | yes | yes | yes | pending | 第一层已接入 |
| trend-agent | yes | yes | yes | yes | pending | 第一层已接入 |
| writer-agent | yes | yes | yes | yes | partial | 第二层部分接入 |

## 说明
- `tech-explorer-agent` 当前作为先行验证代理
- `general-agent` / `writer-agent` / `cognitive-agent` 已补入第二层行为口径（lint/review + query gate/candidate 方向）
- `stock-analyst-agent` / `trend-agent` 已完成 AGENTS.md 级别第一层接入
- 更深的 skill / workflow / 脚本级缝合仍待后续推进
