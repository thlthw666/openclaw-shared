---
description: 子代理结束后的结果收口协议，确保 closeout 时带齐证据、风险与后续动作。
---

# Subagent Result Closeout Runner

## Purpose

把已完成的 child session 结果，显式收口回文件化 orchestration 状态。

路径：

`launcher-state -> child session log -> closeout runner -> queue Done + launcher-state closeout + closeout-state + runtime registry reconcile + surface consistency`

这一步解决的问题不是“如何启动子任务”，而是：
- 子任务已经完成了
- 最终结果已经存在于 child session
- 但 `tasks/QUEUE.md` 仍停在 `In Progress`
- launcher-state 也还没有明确标记“已收口”

## Boundary

它 **会**：
- 读取 launcher-state 中的 `selected_title / queue_path / child_session_id`
- 从 child session log 提取最后一条 assistant 文本结果
- 自动生成 Done 行（可带首个 URL，例如飞书文档链接）
- 把 queue 从 `In Progress` 收口到 `Done`
- 回写 launcher-state 的 `closeout` 字段
- 通过 `visible_broadcast.closeout` 记录 final done 是否已经显式回执到主会话
- `auto` 模式下默认走 `chat.inject` 追加 assistant note，避免把内部 closeout 再注入成 `cli` 当前事件
- 同时计算 `reply_contract`：若 parent session 当前是内部事件且最近外部来源是 Feishu / 其他用户消息，则明确标记“不要 reply_to_current，应转向 latest external event”
- 在 `deliver=true` 且 `reply_contract` 能稳定解析到 Feishu 外部目标时，closeout 会额外调用最小 last-mile executor：保留主 session note，同时把 final done / doc_url 主动外发给当前 Feishu 用户，而不是只停在内部 transcript
- 在 `~/.openclaw/subagents/runs.json` 中为当前 child run 做幂等 runtime reconciliation（仅当 closeout 已成立且 active descendants = 0）
- 额外写出 `surface_consistency`，明确“用户稳定结束态”与 `/subagents list` eventual view 的关系
- 最终 closeout 回执里直接补一句：**以本回执为准；即使 `/subagents list` 稍后才刷新，也无需再催**
- 额外写一份 `closeout-state.json`
- 支持 dry-run / write / 幂等重跑

它 **不会**：
- 充当 watcher / daemon
- 无限等待 child session 结束
- 代替 launcher 本身去 spawn 子任务
- 假装已有 supervisor loop

## Recommended command

Dry-run：
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py \
  --launcher-state tasks/subagent-launcher-state-bdpan-6-9.json
```

真实写入：
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py \
  --launcher-state tasks/subagent-launcher-state-bdpan-6-9.json \
  --closeout-state tasks/subagent-closeout-state-bdpan-6-9.json \
  --write
```

如需在 smoke / 临时目录中显式指定 runtime registry：
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py \
  --launcher-state tasks/subagent-launcher-state-bdpan-6-9.json \
  --closeout-state tasks/subagent-closeout-state-bdpan-6-9.json \
  --registry /tmp/openclaw-subagents/runs.json \
  --write
```

显式模拟 final done 可见回执：
```bash
python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py \
  --launcher-state tasks/subagent-launcher-state-bdpan-6-9.json \
  --closeout-state tasks/subagent-closeout-state-bdpan-6-9.json \
  --announce-mode mock \
  --write
```

## Smoke path

```bash
python3 skills/orchestration-frontdoor/scripts/run_subagent_closeout_smoke.py
python3 skills/orchestration-frontdoor/scripts/run_subagent_mixed_source_reply_smoke.py
python3 skills/orchestration-frontdoor/scripts/run_subagent_runtime_consistency_smoke.py
python3 skills/orchestration-frontdoor/scripts/run_subagent_done_visible_smoke.py
python3 skills/orchestration-frontdoor/scripts/run_subagent_surface_consistency_smoke.py
```

## Honest claim boundary

现在可以诚实地说：

> 子任务完成后，系统已经有一条显式、可重跑、可回归的 closeout path：不仅会把 queue 收口并把 final done 显式回执到主会话，还会在文件化 orchestration 所依赖的 runtime registry 里，把当前 child run 幂等收成 finished；若当次发送 miss，heartbeat bridge 还能按签名补发并补做 runtime reconcile。并且，最终回执现在会明确告诉用户：**以这条回执为准，无需再靠 `/subagents list` 二次确认是否结束。**

但还不能说：

> 系统已经改写了 OpenClaw 原生 in-memory runtime，所以 `/subagents list` 永远不会再出现任何瞬时 running。

后者仍然属于上游 runtime 的体验增强；当前 phase 解决的是**用户稳定结束态 + 文件化 orchestration 最终一致性**。
