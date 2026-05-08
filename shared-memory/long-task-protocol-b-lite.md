# Long Task Protocol (B-lite+, no heartbeat)

- lifecycle: P1
- source: workspace-general-agent + workspace-tech-explorer-agent
- scope: cross-agent stable rule

## Core Rule

对长任务默认采用 **B-lite+**：
- 主代理负责 **recall / planning / acceptance**
- 子代理负责 **long-running execution**
- 默认 **不依赖 heartbeat**，只保留按需状态检查兜底

## Routing

- 短任务直接做：信息问答、单步工具调用、小修小补、通常 `<5` 次工具调用内可完成
- 长/重任务优先 spawn：预计 `>5` 分钟、`>5` 次工具调用、大量搜索/文件探索/批量生成/长等待流程
- 不要 spawn：强依赖当前对话细语境、需要边做边追问、单轮就能收口、高风险外发需主代理当场确认

## Main Agent Responsibilities

主代理在 spawn 前先压任务包，最少包含：
- Goal
- Constraints
- Success Criteria
- Relevant Memory
- Do Not Do
- Deliverable

规则：涉及持续项目、历史偏好、长期上下文时，先由主代理做记忆召回，再把压缩后的相关记忆传给子代理；不要把全量记忆搜索甩给子代理。

## Subagent Contract

子代理只负责执行，不改目标，不擅自扩 scope。

回传结构固定为：
- Status: success | partial | failed
- Result: 核心结果
- Evidence: 关键依据 / 文件 / 链接 / 产物
- Risks: 风险点 / 未完成项 / 卡点
- Next: 需要主代理决定或补做的下一步

## Acceptance Gate

子代理完成 ≠ 用户可交付。

主代理必须做验收，至少检查：
- 是否真正回答原问题
- 是否满足约束与成功标准
- 证据是否足够
- 是否遗漏关键子问题
- 结果是否适合直接发给用户

## User-visible States

对用户只暴露四态：
- accepted
- running
- completed
- failed-or-stuck

默认话术：
- 接单：已收到，我放到后台处理，完成后回你。
- 完成：已完成，下面是结果。
- 异常：任务未正常完成，我查到问题在 X 层；下一步建议 Y。
- 查状态：如果你中途想查进度，直接说：查下刚才任务状态。

## Milestone Feedback Contract（四段回执，P0）

适用条件：
- 预计执行 **>30 秒** 的任务
- 任何 **spawn 给子代理 / ACP** 的任务
- 任何用户明确要求“继续推进 / 跟进 / 长任务技能 / 阶段反馈”的任务

最小回执要求：
1. **accepted**（接单）—— 3 秒内给用户体感确认
2. **running**（开工）—— 真正进入执行后说明当前阶段
3. **running**（里程碑 / 卡点）—— 阶段切换、关键产物落地、阻塞出现时必须更新
4. **completed / failed-or-stuck**（收口）—— 结果、链接、风险、下一步一次说清

默认里程碑颗粒度：
- 已启动
- 已完成关键输入 / 核查 / 检索
- 已完成核心执行
- 已生成主产物 / 主文档链接
- 正在同步尾部结果 / 等待确认

禁止事项：
- 禁止只在开始和结束说话，中间长时间静默
- 禁止任务已落地产物，但用户侧没有任何可感知进度
- 禁止把内部 completion event 当成用户已收到结果

## Delivery Closeout Ownership（主代理收口责任，P0）

规则：**子代理完成 ≠ 用户已交付。** 主代理必须承担最后收口责任。

主代理在 `completed` 前必须确认：
- 原问题是否真正被回答
- 约束 / 成功标准是否满足
- 关键证据或链接是否存在且可用
- 是否仍有未解释的风险或缺口
- 用户侧是否已经收到结果，而不是只在内部事件中显示 success

若出现“子代理已成功但用户未收到”的迹象，主代理的兜底动作：
1. 查 `sessions_history`
2. 查产物文件 / 报告 / 文档链接
3. 判断属于：已完成未送达 / 部分完成 / 真失败
4. 由主代理自行补发用户可读总结

补发时要求：
- 优先回复当前会话，不依赖子代理自己 announce
- 先给结论，再给证据 / 链接，再说风险 / 下一步
- 明确当前状态属于 `completed` 还是 `failed-or-stuck`

## On-demand Status Inspection

不做 heartbeat 轮询。只有以下情况才查：
- 用户主动询问进度
- 系统明显出现“应该有结果但迟迟没有”的症状

检查顺序固定：
1. sessions_list
2. sessions_history
3. session_status
4. openclaw status
5. 必要时 logs

判定只落四类：
- 仍在执行
- 已完成但未送达
- 运行失败
- 渠道或网关异常
