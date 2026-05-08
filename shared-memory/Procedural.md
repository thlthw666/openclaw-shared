# Global Procedural Memory (Shared)
_Durable "How-to" logic shared across all agents._

## P-2026-04-01-01 Feishu Doc Multi-Part Write
- **Condition**: Writing docs > 2000 chars.
- **Recipe**: 
  1. Create doc with summary/header.
  2. Immediate return of URL.
  3. Parallel/Sequential append by chunks.

## P-2026-04-01-02 Image Gen to Feishu
- **Condition**: Every image script run.
- **Recipe**:
  1. Check context usage (flush if >60%).
  2. Run script.
  3. Scan FEISHU_SEND: tags.
  4. Instant `feishu_im_bot_image` to source channel.

## P-2026-04-01-03 Model Config Change SOP
- **Condition**: Any model provider registration, default model switch, or model deletion.
- **Goal**: 确保配置变更不导致网关崩溃或代理失联。
- **Recipe**:
  1. 备份当前 openclaw.json（`cp openclaw.json openclaw.json.bak.$(date +%Y%m%d_%H%M%S)`）。
  2. curl 验证端点有效性：`curl -s -o /dev/null -w "%{http_code}" <baseUrl>/chat/completions -H "Authorization: Bearer <key>" -d '{"model":"<name>","messages":[{"role":"user","content":"hi"}]}'`。
  3. 仅当返回 200 且响应含有效 content 时，才写入配置。
  4. 写入后执行 `openclaw gateway restart` 并验证代理可正常回复。
  5. 若验证失败，立即从备份恢复并重启。

## P-2026-04-01-04 System Bug Audit SOP
- **Condition**: User asks to "检查 bug" / "系统自检" / "架构检查"。
- **Goal**: 系统性排查 5 个维度问题。
- **Recipe**:
  1. 配置错误：env 变量、API key 是否对应正确服务。
  2. 废弃资源：符号链接、僵尸进程、孤儿端口。
  3. 服务健康：代理进程存活性、端口可达性。
  4. 安全审计：权限配置、allowFrom、groupPolicy。
  5. 版本状态：OpenClaw 是否有可用更新。
- **Delivery**: 按严重程度排序报告，安全项需用户确认后才修。

## P-2026-04-02-01 Article Card Closed Loop
- **Condition**: User message contains article URL + extraction intent（如“萃取/抽卡/入库/写入多维表格”）。
- **Goal**: 把单篇文章稳定折叠成可写入飞书多维表格的结构化对象。
- **Criteria**:
  1. `match` 命中 URL + 意图，`should_route=true`；
  2. 抓取路径明确：微信走 `wechat-reader`，非微信先 `web_fetch` 再传 `--article-md-path`；
  3. `run` 产出 `bitable_main_fields` 与扩展层 records；
  4. 对外宣称“可直接调用”前，至少通过单测 + `match/plan` smoke。
- **Delivery**: `bitable_payload.json` + 主表/扩展层写表动作；若扩展层失败则回退单表 `bitable_card_fields`。
- **Recipe**:
  1. 先跑 `python3 scripts/automate_extraction.py match` 做路由判定；
  2. 再跑 `plan`，确认抓取方式与下一步命令；
  3. 微信链接直接 `run`，非微信先抓正文再 `run --article-md-path`；
  4. 写表顺序固定为：主表 `create` → 扩展层 `batch_create` → 必要时单表回退；
  5. 验收证据至少包含：`python3 -m unittest skills/article-card-to-bitable/tests/test_extract_cards.py` 通过，且 `match/plan` 输出与路由规则一致。

## P-2026-04-02-02 Heartbeat Fallback Delivery Closed Loop
- **Condition**: 定时 heartbeat / 巡检任务需要在固定槽位交付，但搜索层或外部检索出现失败。
- **Goal**: 即使搜索层失效，也不能让正式槽位断档；要维持“报告 → 文档 → 回读校验 → 状态更新”的闭环。
- **Criteria**:
  1. 先完成 `state -> slot -> 标题/备份` 对账，确认是否已有缺口；
  2. 若 `web_search` 或其他搜索层失败，立即回退 `web_fetch + AP/CNBC/官方页面 + GetDayTrends/Trends24`，不中止整轮；
  3. 必须产出本地报告和飞书文档，并回读确认本轮标题存在；
  4. 必须同步结构化存档（如 bitable）并更新状态文件 / task-graph。
- **Delivery**: 固定槽位文档链接 + 本地备份报告 + 已校验标题 + 已更新的 state/task-graph/结构化记录。
- **Recipe**:
  1. 先做 isolated audit，按 runbook 检查 state、正式槽位标题和本地备份；
  2. 根据当日 `runs` 判断本轮是 full 还是 incremental；
  3. 搜索层失败时，不重试到空跑，直接切换回退源完成最低可用版；
  4. 写文档后立刻回读标题，再写本地报告；
  5. 最后同步 bitable、state、task-graph；若补的是正式槽位，再补发摘要通知。

## P-2026-04-02-03 Historical "记录" Backfill Closed Loop
- **Condition**: 心跳巡检或对账时发现用户说过“记录”的事项只落在单一系统，未形成任务/看板/日历闭环。
- **Goal**: 把历史事项补齐到三条持久化链路，恢复一致性。
- **Criteria**:
  1. 原始 Feishu 任务已补成最终状态（或缺失时补建）；
  2. 任务看板存在对应记录，且状态/分类与事实一致；
  3. 飞书日历存在对应时间块；
  4. 残留脏记录、未核验系统或其他尾巴被明确列出。
- **Delivery**: task GUID + bitable record_id + calendar event_id + residual gaps/check items。
- **Recipe**:
  1. 先核对 daily notes/历史任务，确认该事项曾被要求“记录”；
  2. 回填 Feishu 任务完成态或补建缺失任务；
  3. 在任务看板新增/修正对应记录，校准状态与分类；
  4. 在飞书日历补建历史事项时间块；
  5. 复核未完成任务数、脏记录与未覆盖系统，只报告剩余缺口。

## P-2026-04-02-04 Cron Audit & Consolidation SOP
- **Condition**: 多代理定时任务数量增长、出现空转或重复执行。
- **Goal**: 精简 cron 总数，砍掉空转/重复条目，保留有实际逻辑的。
- **Criteria**:
  1. 每条 cron 必须能证明有实际输出（非纯 HEARTBEAT_OK 空转）；
  2. 相同 payload 的多代理 cron 应合并为单条统一脚本；
  3. 合并后的脚本负责遍历所有 workspace 并产出合并报告；
  4. 保留的 cron 数量 < 原数量 70%。
- **Delivery**: 已删除的 cron 列表 + 合并后的统一 cron 名称 + 首次运行验证通过。
- **Recipe**:
  1. `openclaw cron list` 拉全量，按代理×类型分组；
  2. 逐条检查 HEARTBEAT.md / task 内容 / 最近 delivery 状态，标记空转项；
  3. 相同 payload 的条目只保留一个代理执行，脚本改为遍历所有 workspace；
  4. `openclaw cron delete` 删除冗余条目，重命名保留条目；
  5. 等待首次执行，确认产出正常。

## P-2026-04-03-01 Auto-Dream Manual Fallback Closed Loop
- **Condition**: Auto-Dream v2 已执行，但脚本只有日志探测/占位输出，未产出结构化提取结果。
- **Goal**: 即使抽取器未完工，也要保持“执行尝试 → 闭环提炼 → 分层写回 → 留痕”的每日梦境整理闭环。
- **Criteria**:
  1. 先执行一次 `python3 scripts/dream_v2.py` 作为真实巡检尝试；
  2. 明确本轮 source log（优先今日 `memory/YYYY-MM-DD.md`，不存在则回退昨日）；
  3. 若脚本未产出可用结果，则只围绕 `goal -> criteria -> delivery` 做最小必要人工提炼；
  4. 共识类 SOP/索引写入 shared-memory，本地执行细节写入各 workspace 的 memory-system；
  5. 必须在 `memory/dream-log.md` 记录日期、source、fallback 原因与写回结果。
- **Delivery**: 已更新的 shared/local Procedural & Index 文件 + `memory/dream-log.md` 执行记录。
- **Recipe**:
  1. 跑 `dream_v2.py`，确认不是“未执行就手工补”；
  2. 读取最近可用 daily log，忽略闲聊与过程噪声，只保留已闭环任务；
  3. 先抽共享 SOP，再抽本地索引/入口映射，避免把私有细节写进共享层；
  4. 写回后追加 dream-log，注明本轮是否为 placeholder fallback；
  5. 若发现抽取逻辑缺失或目标文件错位，再单列为 Gap，而不是伪装成成功自动化。

## P-2026-04-03-02 Feishu Diagnostic Exec Closure
- **Condition**: 任一代理在 Feishu 当前会话里做诊断/排查，需要使用 `exec` 或 `process`。
- **Goal**: 保持“排查动作 → 根因结论 → 会话安静收口”的闭环，避免后台命令完成通知把旧系统回执刷回当前会话。
- **Criteria**:
  1. 排查命令优先一次跑完，不默认后台化；
  2. 若 `exec` 返回 still running，必须继续 `process poll` 到完成，或主动 `kill`；
  3. 回复用户前不得遗留本轮排查产生的未收口进程；
  4. 输出中能明确区分“通道故障”和“后台 exec 回执噪声”。
- **Delivery**: 已验证的根因说明 + 无后续 `Exec completed / Exec failed` 噪声回刷。
- **Recipe**:
  1. 先用最小范围命令拿证据，不做高噪声全盘扫描；
  2. 能前台完成就前台完成，避免为图省事丢后台；
  3. 只要出现 still running，立刻 poll/kill 收口；
  4. 收口完成后再回复，把“无遗留尾巴”作为验收条件之一。

## P-2026-04-03-03 TDX Subchart Compatibility Closure
- **Condition**: 用户要把复杂分钟级/横截面因子改写成通达信副图，且出现“公式可编译但副图整块空白”。
- **Goal**: 保住可显示、可复制、可交付的兼容版副图，而不是执着于原始因子的全量复刻。
- **Criteria**:
  1. 先明确原策略中哪些部分超出通达信能力边界，避免承诺“原样复刻”；
  2. 首版交付优先 5 分钟副图近似版，只保留少数核心变量；
  3. 若副图空白，优先排查 `INDEXC`、`AMOUNT`、过强过滤链和复杂资金代理逻辑；
  4. 回退版必须做到 OHLCV-only、少过滤、连续输出，并用极简探针确认环境可显示；
  5. 最终交付以“用户环境能正常显示”为验收，不以理论还原度为唯一标准。
- **Delivery**: 可复制的通达信副图公式 + 对能力边界/近似关系的说明 + 经用户确认可显示的兼容版。
- **Recipe**:
  1. 先把原文拆成“可保留核心”和“无法原样映射的高阶链条”；
  2. 首版只保留成交量放大、相对热度、主卖估计、回流-虹吸净差等少数核心；
  3. 一旦用户反馈空白，立即退回 OHLCV-only 骨架，去掉 `INDEXC`/`AMOUNT`/严格阈值/大量 `DRAWNULL`；
  4. 先用 `A:C; B:MA(C,5);` 这种极简探针确认副图通路正常，再逐步恢复复杂度；
  5. 若需要沉淀知识或外部交付，优先写保守结构（如 heading/paragraph/codeBlock）避免富文本 schema 冲突。

## P-2026-04-03-04 Fixed Slot Gap Repair Closure
- **Condition**: heartbeat/watchdog 对账时，发现当日 `08:00 / 13:00 / 20:00` 任一正式槽位已到时点但主文档缺标题或缺正式落槽。
- **Goal**: 用最小补记把缺口补回同一日报链路，不新开分支，也不打乱后续正式槽位节奏。
- **Criteria**:
  1. 必须先做 `state -> slot -> 主文档标题` 对账，确认缺的是“正式槽位”而不是普通 heartbeat；
  2. 补写后仍落在同一份当日文档，并回读确认对应固定标题存在；
  3. 至少同步 1 条结构化记录（如 bitable 主线）并把下一正式槽位指回后续固定时点；
  4. 若外部抓取失败，可用“故障补记版”完成最低可用交付，但不能空跑退出。
- **Delivery**: 补齐后的固定标题 + 本地报告 + 最少 1 条结构化记录 + 已更新的下一槽位状态。
- **Recipe**:
  1. 先看 state 和主文档，确认缺的是哪个固定时点；
  2. 已过时点时，优先补这个缺口，不直接跳到下一轮新采集；
  3. 外部抓取失败就写故障补记版，把主线判断和异常来源交代清楚；
  4. 写完立刻回读标题，再补本地 report 与结构化存档；
  5. 最后把 state/task-graph 的“下一正式槽位”推进到后续固定时点。

## P-2026-04-03-05 Skill Graph Warning-Only Audit Closure
- **Condition**: 当日 skill-graph 审计已产出报告，工单同步已完成，且结果只有 warning、没有 critical。
- **Goal**: 把“审计 -> 工单刷新 -> 摘要留痕 -> 静默收口”做成闭环，既保留整改入口，又不为非阻断问题制造额外噪声。
- **Criteria**:
  1. 有可追溯的审计报告与同步结果；
  2. 已区分 `critical` 与 `warning`，确认本轮无用户可见阻断；
  3. 当日 memory 只保留计数、主问题类型与是否需要推送的结论；
  4. 报告路径、看板路径、工单库路径被保留，便于后续代理继续整改。
- **Delivery**: 当日摘要 + 已刷新 remediation board/tickets + 静默结束（无额外推送）。
- **Recipe**:
  1. 先读取审计报告或汇总，确认总量、critical 数、warning 数；
  2. 运行或核对工单同步结果，记录新增/更新/重开/自动关闭计数；
  3. 若 `critical_open=0`，则只把高频问题类型写入 daily memory，不升级为对外告警；
  4. 把 report/board/ticket 落点写入本地索引，方便后续整改从同一入口恢复；
  5. 仅当出现 critical 或用户可见交付受阻时再升级为推送/显式异常。

## P-2026-04-04-01 Cross-Day Slot Repair Before Daily Reset
- **Condition**: 跨日后的第一次 isolated heartbeat 对账，发现上一日 `20:00 增量` 正式槽位缺失，但新的一天尚未开始 `08:00 全量`。
- **Goal**: 先把上一日正式槽位补齐，再把 state 安全复位到新日期，保证昨日闭环和今日首槽基线同时成立。
- **Criteria**:
  1. 必须先确认缺的是“上一日固定槽位”，不是普通 watchdog 记录；
  2. 补写后，本地必须出现对应的上一日 `reports/YYYY-MM-DD-2000-heartbeat.md`，且主日报回读确认 `20:00 增量巡检` 标题存在；
  3. 至少同步 1 条 `20:00 增量` 结构化补记记录；
  4. 补槽完成后，`memory/heartbeat-state.json` 必须复位到新日期的 `runs=0 / mode=full`，并把任务图下一步指回当日 `08:00 全量巡检`；
  5. 若距上次正式巡检已超过 4 小时且当日 dream 尚未执行，再静默触发 Auto-Dream v2，不阻塞主 heartbeat 闭环。
- **Delivery**: 上一日 `20:00` 正式标题补齐 + 本地 2000 备份 + 1 条结构化补记 + 新日期 state/task-graph 已复位。
- **Recipe**:
  1. 先做 `state -> 槽位 -> 主日报标题` 对账，判断上一日 `20:00` 是否缺口；
  2. 缺口存在时，优先补上一日 `20:00`，不要直接跳到新一天的 `08:00`；
  3. 写完立刻回读标题，再补本地 `2000` 报告和 1 条结构化记录；
  4. 然后把 state 切到新日期 `runs=0 / mode=full`，并把 task-graph 的下一步改回当日 `08:00 全量巡检`；
  5. 最后检查是否满足 Auto-Dream 触发条件，满足则静默拉起，不等待结果。

## P-2026-04-04-02 Auto-Dream Evidence Ladder
- **Condition**: 某个 workspace 的 Auto-Dream v2 已执行，但今日/昨日 daily log 缺失，或脚本只返回探测/空输出。
- **Goal**: 让梦境整理仍基于最近可验证的任务闭环证据完成，而不是把 `No logs found` 误当成完成。
- **Criteria**:
  1. 必须先真实执行一次 `python3 scripts/dream_v2.py`；
  2. source 选择顺序固定：今日 daily log → 昨日 daily log → `<workspace>/memory/task-progression.log` 中最近的 `verified_progress` / `autodream-v2-evolution` / 已闭环交付事件；
  3. 只提炼具备 `goal -> criteria/evidence -> delivery/result` 的闭环，不搬运重复 no-op heartbeat；
  4. 共享层只写跨代理通用 SOP / 索引模板，workspace 私有路径与细节留在本地层；
  5. `memory/dream-log.md` 必须写明 source tier、脚本结果、是否 manual fallback。
- **Delivery**: 已更新的 shared/local 记忆文件 + 有 source tier 的 dream-log 留痕。
- **Verification**:
  - `python3 scripts/dream_v2.py`
  - `grep -nE "verified_progress|autodream-v2-evolution" <workspace>/memory/task-progression.log`
  - `tail -n 5 <workspace>/memory/dream-log.md`
- **Recipe**:
  1. 先跑脚本，确认不是“未执行就人工补”；
  2. 若 daily log 缺口存在，转向 task-progression 只找已验收事件；
  3. 先抽共享 SOP，再抽本地路径/入口；
  4. 最后写 dream-log，注明本轮是否为 evidence-ladder fallback。

## P-2026-04-04-03 Auto-Dream Completion Proof Separation
- **Condition**: task-graph / heartbeat / 其他代理日志提示“Auto-Dream 已拉起或已做过”，但当前 workspace 缺少今日 `memory/dream-log.md` 完成记录。
- **Goal**: 区分“跨代理 kickoff”与“本地 workspace 已完成写回”，避免把别的代理的触发动作误判成当前工作区已经完成。
- **Criteria**:
  1. 其他代理的 `spawned_subagent` / `already done today` 只算触发或外部观察，不算本地完成证明；
  2. 当前 workspace 是否完成，必须以今日 `memory/dream-log.md` 的 done 记录为准；
  3. 若 daily log 缺失，可回退本地 `memory/task-progression.log` 取证，但完成证明仍回写到 `memory/dream-log.md`；
  4. 共享层只沉淀这条判定规则，workspace 私有 source 与落点保留在本地层；
  5. 只有 shared/local 记忆文件和本地 dream-log 都写回后，才算本轮真正闭环。
- **Delivery**: 各 workspace 都有自己的当日 dream-log 完成记录；heartbeat 不会因“别处已 kickoff”而误跳过本地梦境整理。
- **Recipe**:
  1. 先读取 task-graph 或 task-progression 中的 dream kickoff 信号；
  2. 立即核对 `<workspace>/memory/dream-log.md` 是否已有今日 done 行；
  3. 若缺失，则在当前 workspace 重新执行 Auto-Dream，并按 evidence ladder 取证；
  4. 写回 shared/local 记忆后，再以 dream-log done 行作为唯一完成凭证。

## P-2026-04-04-04 TDX Article Approximation Delivery Closure
- **Condition**: 用户给出量化文章，要求“认真分析 + 批判性优化 + 改写成通达信指标 + 写入共享知识库”，而原策略含分钟级数据、横截面标准化或其他通达信无法原样承载的链条。
- **Goal**: 不伪装“原样复刻”，而是把不可移植因子折叠成可显示、可解释、可交付的通达信近似版，并完成知识沉淀闭环。
- **Criteria**:
  1. 先明确不可直译部分（如分钟级数据、横截面标准化、双层标准化后再做波动率）；
  2. 保留可迁移核心，只抽象成“放量方向状态识别 + 异常扰动强度”，不把高波动直接当买点；
  3. 实战层必须补上可落地优化（时间序列近似、实体质量过滤、单次/持续放量双通道、趋势确认）；
  4. 最终交付至少同时落两处：本地报告 + 共享知识条目。
- **Delivery**: 一份本地 Markdown 报告 + 一条共享知识库笔记（含最终近似指标结论与落地说明）。
- **Recipe**:
  1. 先拆原文：哪些是思想内核，哪些是通达信边界外的计算链；
  2. 把不可移植部分显式收口，再给出可执行的近似替代；
  3. 用少数稳定组件重建公式逻辑，优先可显示、可解释、可复用；
  4. 产出本地报告后，再同步写入共享知识库，形成可复查交付链。

## P-2026-04-05-02 Auto-Dream Cross-Day Source Dedup
- **Condition**: Auto-Dream 在跨日后运行，`dream_v2.py` 会回退读取昨日 daily log，但 stdout 只打印运行日日期。
- **Goal**: 避免把“运行日”误判成“source log 日期”，也避免对同一份昨日闭环重复抽取。
- **Criteria**:
  1. 先真实执行一次 `python3 scripts/dream_v2.py`；
  2. 明确 actual source file（今日 `memory/YYYY-MM-DD.md` 不存在时，回退昨日）；
  3. 对照 `memory/dream-log.md`，确认该 source 是否已在前一轮完成抽取；
  4. 若没有更新 source / 新闭环证据，则不重复写 shared/local memory，只追加执行留痕；
  5. `dream-log` 必须同时记 runtime date、actual source date 与 dedupe 结论。
- **Delivery**: 一条带 source proof 的 `memory/dream-log.md` 记录；若 source 未变化，则以 dedupe/no-new-extraction 收口。
- **Recipe**:
  1. 运行脚本，保留原始 stdout；
  2. 解析最近可用 daily log 的实际日期，而不是直接信任 stdout 日期；
  3. 检查上一条 dream-log 是否已经覆盖该 source；
  4. 只有出现新的闭环证据时才追加 shared/local memory；否则只做去重留痕；
  5. 把“runtime date ≠ source date”的 caveat 写入索引或日志，防止后续代理误判。

## P-2026-04-05-01 Auto-Dream Task-Graph Closeout
- **Condition**: Auto-Dream heartbeat 已静默拉起子代理，但当前 workspace 还缺少可验证的完成收口。
- **Goal**: 完成 `kickoff -> 分层提炼 -> 写回 -> task-graph 收口` 的最后一跳，避免任务图长期停留在“执行中”。
- **Criteria**:
  1. 先真实执行一次 `python3 scripts/dream_v2.py` 并保留原始输出；
  2. 若脚本只返回探测信息或 `No logs found for today.`，则按 evidence ladder 从最近可用 daily log 或 `memory/task-progression.log` 抽取已闭环证据；
  3. shared-memory 与各 workspace `memory-system/` 的写回目标至少完成一次核对或更新；
  4. `<workspace>/memory/dream-log.md` 必须追加当日 done 记录，注明 source tier / fallback / 写回结果；
  5. 只有在以上步骤完成后，才把 `shared-memory/task-graph.json` 中 `autodream-v2-evolution` 改为本轮已完成、等待下次触发。
- **Delivery**: 已更新的 shared/local 记忆文件 + `dream-log.md` 完成行 + 已收口的 `task-graph.json` phase。
- **Recipe**:
  1. 先跑 `dream_v2.py`；
  2. 再判定 source tier（今日 daily -> 昨日 daily -> task-progression）；
  3. 只提炼 `goal -> criteria/evidence -> delivery/result` 的闭环；
  4. 先写 shared/local 记忆，再写 dream-log；
  5. 最后更新 task-graph，把 kickoff 和 completion 明确分开。

## P-2026-04-05-03 Global Skill Bundle Install via Tarball Fallback
- **Condition**: 需要把一个 GitHub skills 仓库安装成多代理共享资产，但 Git 直连不稳定或失败。
- **Goal**: 保持“仓库获取 -> 全局落盘 -> 软链暴露 -> 依赖补齐 -> 多代理可读”的闭环，而不是因为拉取方式失败中断交付。
- **Criteria**:
  1. 仓库主体统一落在 `/root/.openclaw/vendor/<repo>`；
  2. 对外使用 `/root/.openclaw/skills/<prefix>-*` 软链暴露，而不是在各 workspace 分散复制；
  3. 关键子项目依赖已完成安装，必要运行依赖已补齐；
  4. Git 直连失败时允许切换 GitHub 官方 codeload tarball，只要最终目录与功能等价；
  5. 交付验收以“多代理均可读取共享技能目录”为准，不以获取协议为准。
- **Delivery**: 一套全局共享技能安装完成，所有代理通过同一技能入口复用。
- **Recipe**:
  1. 先尝试常规 Git 拉取；
  2. 若直连失败，改用官方 tarball 获取仓库内容；
  3. 把仓库落到 `/root/.openclaw/vendor/<repo>`；
  4. 将可用技能软链到 `/root/.openclaw/skills/<prefix>-*`；
  5. 针对带运行时依赖的子技能补齐依赖，再验证代理侧可读取。



## P-2026-04-06-01 Auto-Dream Closure-Only Filter
- **Condition**: Auto-Dream v2 已执行，但本轮可用证据主要是 kickoff、waiting state 或 no-op heartbeat，未形成新的 `goal -> criteria/evidence -> delivery/result` 闭环。
- **Goal**: 保持 durable memory 干净，只沉淀真正收口的新闭环，不把“等待中/无动作”重复写成新知识。
- **Criteria**:
  1. 必须先真实执行一次 `python3 scripts/dream_v2.py`；
  2. 证据按 `daily log -> task-progression.log -> task-graph.json` 梯度补位；
  3. 只有形成新的 `goal -> criteria/evidence -> delivery/result` 时，才新增 Procedural / Index 条目；
  4. 若本轮只有 waiting/no-op 状态，则不重复生成 Index，也不复制旧闭环；
  5. 无论是否提炼出新条目，都必须补写 `memory/dream-log.md`，并在需要时把 task-graph 从 kickoff 收口到 done。
- **Delivery**: 去重后的 durable memory + 有证据链的 dream-log + 已收口的 task-graph（如适用）。
- **Recipe**:
  1. 跑脚本并保留 stdout；
  2. 对照最近一轮 shared/local durable memory，先判断“是不是新闭环”；
  3. 过滤 waiting/no-op heartbeat；
  4. 只有净新增闭环或新路径映射时才写 Procedural/Index；
  5. 最后补 dream-log，必要时再收口 task-graph。

## P-2026-04-07-01 Perspective Skill Regression-First Patch Loop
- **Condition**: 某个 perspective skill 已有可用初版，但在不同题型上强弱不均，并开始暴露“过度内归因 / 被答成成长教练 / 对高外部性问题缺少降权”的风险。
- **Goal**: 在不整版重写的前提下，把 skill 从“能回答”推进到“知道何时主答、何时降权、何时双层回答”。
- **Criteria**:
  1. 先用多个真实问题做批判性复盘，明确强 / 中 / 弱场景；
  2. 把增强方向先锁成 checklist / notes，再动本体；
  3. 直接把问题分型（如 A/B/C）、高风险触发词和双层回答机制补进 `SKILL.md`；
  4. 用 B/C 类高压题继续回归，确认“降权”和“现代结构补层”真的被触发；
  5. 下一轮优化优先算法（路由 / 模板 / 验证 / 失效判断），而不是只继续堆素材。
- **Delivery**: 已更新的 perspective `SKILL.md` + checklist/notes + 回归验证题库。
- **Verification**:
  - 初版实战复盘能区分强 / 中 / 弱；
  - 本体中已出现问题分型、降权边界、双层回答；
  - 压测题已回写到 validation artifact。
- **Recipe**:
  1. 先做真实问题复盘，不靠自评；
  2. 先锁增强清单，再直接补本体；
  3. 用“分型 + 降权 + 双层回答”解决能力边界，而不是堆更多漂亮表述；
  4. 再拿高外部性 / 高解释空间问题做回归；
  5. 若回归后瓶颈转向调用稳定性，就把后续资源转到算法层。

## P-2026-04-07-02 Skill Graph Critical Audit Sync Closure
- **Condition**: 当日 skill-graph 审计同步完成，且 `critical_open > 0`，板上出现新的 critical offender。
- **Goal**: 把“审计 -> 工单刷新 -> critical 定位 -> 留痕交接”做成闭环，不把“问题未修复”误写成“任务未完成”。
- **Criteria**:
  1. 最新 audit report、remediation board、sync history 三处时间与计数一致；
  2. 已记录 `created / updated / reopened / auto_resolved`；
  3. `critical_open` 与具体 critical offenders 被单列；
  4. 共享层保留跨代理可复用的产物入口，workspace 层保留本地跟进入口。
- **Delivery**: 已更新的 remediation board / ticket store / history + critical offender list + shared/local artifact paths。
- **Recipe**:
  1. 先从 daily note 锁定当日 summary，再对账 board/history；
  2. 只把“审计同步闭环”当完成，不把“问题本身已解决”混为一谈；
  3. 若 `critical_open > 0`，单列 offender 名称与严重度，作为后续整改入口；
  4. 共享层写通用 SOP 与公共产物路径，本地层写 workspace 专属入口与恢复提示；
  5. 最后在 `memory/dream-log.md` 记明 source、critical 数与是否发现冲突/缺口。

## P-2026-04-08-01 Workflow Trace Closure Gate
- **Condition**: Auto-Dream v2 读取 `tasks/workflow-traces/*.json`，同一主题下同时出现已闭环 trace 与未闭环 partial trace。
- **Goal**: 只把真正走完 `goal -> criteria -> verify -> writeback` 的 trace 升级为 durable 记忆，避免把半截执行链误写成稳定规则。
- **Criteria**:
  1. 可升级 trace 至少具备 `goal`、`success_criteria`、`checkpoints`、`verify.evidence`、`writeback_layers`；
  2. 缺 `verify` 或缺 `writeback_layers` 的 trace 只保留为本地恢复入口，不上升 shared procedural；
  3. 若同主题闭环已被既有 Procedural 覆盖，本轮只补本地 index / dream-log，不重复搬运 daily 原文；
  4. `memory/dream-log.md` 需写明 `closed / partial` 的判定结果。
- **Delivery**: 干净的 shared procedural + 本地 trace artifact index + 带判定结果的 dream-log。
- **Recipe**:
  1. 先运行 `python3 scripts/dream_v2.py` 获取候选；
  2. 对照 trace 中的 `goal / success_criteria / checkpoints / verify / writeback_layers` 做闭环判定；
  3. 已闭环且未被覆盖的才升级为 shared rule；
  4. partial trace 只写本地入口，不升级 durable；
  5. 最后在 dream-log 留痕本轮过滤结果。

## P-2026-04-08-01 Cross-Agent Memory MECE Normalization
- **Condition**: 对多个代理做记忆治理、shared 收口或跨代理召回前置时。
- **Goal**: 保持跨代理记忆 MECE：共享层只放去敏后的稳定规则与索引，不把局部 session 噪声写进 shared-memory。
- **Recipe**:
  1. 先在各 workspace 合并 `YYYY-MM-DD-HHMM.md` 碎片到同日主文件；
  2. 原碎片统一归档到 `memory/archive/merged-fragments/YYYY-MM/`；
  3. 重建各自 `memory/.abstract` 与 `shared-memory-pointer.md`；
  4. 本地 Procedural / Index 记录 audit 锚点；
  5. shared-memory 只同步跨代理稳定边界与 rollup 结论，不复制本地 session 正文。

## P-2026-04-09-01 Dinox Durable Report Archive Closure
- **Condition**: heartbeat / 巡检发现新的长期有效知识产物，且符合正式共享库准入规则。
- **Goal**: 完成“发现新产物 -> 归档到 Dinox -> 回读验收 -> 留下可追溯 note_id/source path -> 更新状态文件”的闭环。
- **Criteria**:
  1. 源报告已经完成，且被判定为长期有效；
  2. 不是测试条目、阶段汇报、单次扫描快照或半成品 stub；
  3. 归档动作返回可追溯的 `note_id`，且 `note detail` 回读通过；
  4. 至少一处运行证据（如 `task-progression.log`）和一处共享状态（如 `task-graph.json`）同步到归档结果；
  5. 后续 heartbeat 能依据最新归档时间或源路径去重，不重复归档同一产物。
- **Delivery**: Dinox 共享知识条目 + `note_id` + 源报告路径 + 回读验收通过 + 已更新的 task/state 留痕。
- **Recipe**:
  1. 在 `reports/` 中确认相对上次归档后出现了新的 durable artifact；
  2. 先判断该产物是否属于正式知识卡 / SOP / 研究结论；不满足则停止，不入正式共享库；
  3. 将该产物归档到 Dinox 六代理共享知识库；
  4. 立刻执行 `note detail` 回读，确认正文不是空白、不是测试占位、不是残缺 stub；
  5. 记录 `note_id` 与源报告路径；
  6. 回写 `task-progression.log` / `task-graph.json` 等状态文件；
  7. 后续 heartbeat 以最新归档证据做去重，只在出现新产物时再次归档。

## P-2026-04-10-01 Auto-Dream v2 Closure-Only Promotion Gate
- **Condition**: heartbeat / idle 执行 `python3 scripts/dream_v2.py`，准备把 daily 或 trace 内容提升到 shared / local 长期层时。
- **Goal**: 只保留完成闭环链条（`goal -> criteria -> delivery`）与稳定 SOP，避免把过程态、半成品 bullet、路径噪音或敏感值误升格到长期记忆。
- **Criteria**:
  1. 仅提升已被重复验证、可跨任务复用、或已稳定影响多个后续任务的规则/结论；
  2. 运行态对账句（如“已按 / 当前为 / pending / 已复核”）默认不提升；
  3. 以冒号结尾但未展开的半截 bullet 默认不提升；
  4. API key、凭证片段、误判的 token/path/url 一律不写入 shared/index；
  5. 若 `dream_v2.py` 输出与上述门槛冲突，JSON 只视为候选，不直接 apply。
- **Delivery**: 共享层只留下可复用闭环规则与验收口径；敏感值与单任务过程态留在 daily 或直接丢弃。
- **Recipe**:
  1. 先跑 `python3 scripts/dream_v2.py` 获取候选抽取结果；
  2. 逐条检查是否具备 `goal / criteria / delivery` 闭环，且满足升级门槛；
  3. 命中过程态、半成品、敏感值或误判索引时，执行去重/丢弃，不写 shared；
  4. 只有通过门槛的共识规则，才写入 shared Procedural；
  5. 把本轮执行结果追加到 `memory/dream-log.md`，保留是否发现 Conflict/Gap 的证据。

## P-2026-04-18-01 Runtime Pilot Before Global Hook
- **Condition**: 需要把 Governor / RTK 一类重上下文治理逻辑接入 OpenClaw runtime。
- **Goal**: 先拿到可回退、可灰度、可观测的 runtime 承载路径，不直接热改全局 reply bundle。
- **Criteria**:
  1. 内层逻辑已在技能/脚本层通过 benchmark、shadow 或 live evidence 验证；
  2. 已探明真实 runtime hookpoint，但尚未直接全局覆盖；
  3. 必须同时具备 pilot plan、patch/shim rollback plan、apply guide、dry-run / preview；
  4. 单 agent / fail-open / feature-flag / 可回退 是默认上线形态；
  5. 正式长期承载层优先 `pi-agent-core` 的 `transformContext / beforeToolCall / afterToolCall` hooks，外层 reply bundle 仅作 pilot gate / fallback。
- **Delivery**: 可灰度 pilot + 回退方案 + 观测字段 + 扩面判断依据。
- **Recipe**:
  1. 先在 workspace / skill 层完成桥接、shim、模板/指标与 live evidence；
  2. 再定位安装版 runtime 入口，做 hookpoint probe；
  3. 产出 pilot plan、patch/shim plan、apply guide，并先做 dry-run / preview；
  4. 先在单 agent 样本上验证 fail-open 与观测字段；
  5. 只有 pilot 稳定后，才考虑把正式承载迁到 `pi-agent-core` hooks，而不是继续把复杂逻辑堆进 reply bundle。
