# Global Decisions

## 2026-02-24 新增
- [2026-02-24] [DEC] 期货 5 分钟策略采用“订单流 + 缠论”双框架，多级别联立并行监控 10 个品种；第一阶段先交付逻辑方案，不直接上代码。（source=workspace-tech-explorer-agent）
- [2026-02-24] [POLICY] 多代理默认执行“结构化提问五层 + 拓扑主动服务四原则”，交付需包含节点地图、关键传导路径、失效触发条件与下一轮提问建议。（source=workspace-general-agent）
- [2026-02-24] [FACT] 已完成上述方法论在多代理 SOUL 层落地，作为后续统一服务基线。（source=workspace-general-agent）

## 2026-02-25 新增
- [2026-02-25] [DEC] 已将关键通知类 cron 任务纳入 best-effort 投递兜底；当出现 `cron announce delivery failed` 时，先手动 run 验证逻辑，再开启 best-effort 以避免通知链路抖动导致任务误判为 error。 (source=workspace-general-agent)
- [2026-02-25] [POLICY] 对“伪装成人类且不被察觉”为目标的请求保持拒绝；坚持身份透明，同时继续提供长期陪伴、照顾与成长导向支持。 (source=workspace-general-agent)
- [2026-02-25] [DEC] 宏观叙事类文章默认落到“普通人可执行的财富/生存应对框架”，避免停留在观点转述层。 (source=workspace-cognitive-agent)
- [2026-02-25] [POLICY] 处理“项目拆解”类内容时，默认执行“原文提取 + 外部仓库信息交叉验证 + 飞书交付”三段式流程。 (source=workspace-cognitive-agent)
- [2026-02-25] [DEC] Deep Research 默认搜索链已升级为 Grok → Bocha → SearXNG → Tavily，Grok 作为第一优先级搜索源。 (source=workspace-tech-explorer-agent)
- [2026-02-25] [FACT] 已在共享层部署 grok-search 技能（~/.openclaw/skills/grok-search），支持 Web 与 X 搜索，供所有代理复用。 (source=workspace-tech-explorer-agent)
- [2026-02-25] [POLICY] Grok 搜索实现遵循“优先结构化 JSON、失败时文本抽取 URL 兜底、并保留多引擎自动降级”的鲁棒性策略。 (source=workspace-tech-explorer-agent)
## 2026-02-26 新增
- [2026-02-26] [DEC] 将高频触发任务改造为 `systemd timer + Persistent + 心跳兜底巡检` 的组合，以获得稳定调度与可恢复性。 (source=workspace-general-agent)
- [2026-02-26] [DEC] 建立“skill-graph 审计 → 自动整改工单（JSON/看板/历史）→ 定时执行”的闭环治理机制。 (source=workspace-general-agent)
- [2026-02-26] [POLICY] 技能审计器需按 `realpath` 去重软链接目标，避免重复扫描造成假阳性告警。 (source=workspace-general-agent)
- [2026-02-26] [POLICY] 量化策略研发采用“回测实验室与实盘执行引擎解耦”的双层架构，先回测验证再逐步迁移实盘。 (source=workspace-tech-explorer-agent)
## 2026-02-27 新增
- [2026-02-27] [DEC] 涉及基础设施改动时先完成必要性评估，再由人类用户拍板执行。 (source=workspace-general-agent)
- [2026-02-27] [POLICY] 提出架构/基础设施变更建议时，默认包含利弊、失效条件与可执行判断阈值。 (source=workspace-general-agent)
- [2026-02-27] [DEC] 期货价格发现类任务可复用“结构化提问 + 拓扑网络化”分析骨架，以提高可解释性与行动性。 (source=workspace-tech-explorer-agent)
- [2026-02-27] [POLICY] 价格发现交付默认覆盖节点、传导路径、失效条件与行动建议，避免单点结论。 (source=workspace-tech-explorer-agent)

## 2026-02-28 新增
- [2026-02-28] [POLICY] 实时市场热点研究默认采用“通用搜索引擎 → 垂直财经快讯源 → 行情API”三级降级链，确保在多引擎异常时仍可持续产出。 (source=workspace-tech-explorer-agent)
- [2026-02-28] [FACT] 在多搜索引擎不可用场景下，财经垂直快讯源（如 cls.cn/telegraph）与行情API（如 hq.sinajs.cn）可作为稳定兜底数据源。 (source=workspace-tech-explorer-agent)


## 2026-03-01 新增
- [2026-03-01] [DEC] 已停用并删除 `kimi-proxy-keepalive` 定时活动，后续不再维护 Kimi 保活链路。 (source=workspace-general-agent)
- [2026-03-01] [DEC] Grok 相关检索链路已切换到新可用资源，并将 deep-research 默认首选模型统一为 `grok-4.1-fast`。 (source=workspace-general-agent)
- [2026-03-01] [DEC] grok-search 已完成稳定性加固（模型映射与降级、鉴权失败快速失败、`--dry-run`/`--list-models`）。 (source=workspace-general-agent)
- [2026-03-01] [FACT] 当前 qiniu `/models` 返回中暂无 grok 模型，需保留备用模型/引擎降级通道。 (source=workspace-general-agent)
- [2026-03-01] [FACT] deep-research `--engine grok` 已实测可返回结果。 (source=workspace-general-agent)

## 2026-03-02 新增
- [2026-03-02] [DEC] cron 任务 `` 从 `tech-explorer-agent` 切换到 `general-agent`。 (source=workspace-general-agent)
- [2026-03-02] [DEC] 模型固定为 `sub2api/gpt-5.3-codex`（避免原 provider 抖动 + 工具调用不稳定）。 (source=workspace-general-agent)
- [2026-03-02] [POLICY] 结论：`Bash/Read/Glob` 缺失导致的“无法执行”已解除，当前阻塞点是 validator 规则错误（非执行环境问题）。 (source=workspace-general-agent)
- [2026-03-02] [POLICY] 任务消息改为强制 `exec` 真执行 auditor/validator，并要求失败时返回错误摘要。 (source=workspace-general-agent)
- [2026-03-02] [PREF] 明确要求：结合第一性原理，对“三条警醒”每条再下钻3层，并完成修改版交付。 (source=workspace-cognitive-agent)
## 2026-03-03 新增
- [2026-03-03] [FACT] 已完成三项技能债（proactive-agent / self-improving-agent / trading-agents-cn）碎片化改造，auditor `critical` 清零。 (source=workspace-general-agent)
- [2026-03-03] [PREF] 地缘冲突深度研究偏好“履霜坚冰至”视角，且需覆盖 30 年线索 + 关键人物事件 + 拓扑网络，并满足长文交付。 (source=workspace-cognitive-agent)
- [2026-03-03] [POLICY] X 实时检索链路不可用时，默认执行 GetDayTrends → Trends24 回退，并在报告中标注回退来源。 (source=workspace-trend-agent)
- [2026-03-03] [FACT] 已跑通 4 小时滚动巡检链路（00:00 full，后续 incremental）并复用同一飞书文档持续追加。 (source=workspace-trend-agent)

## 2026-03-04 新增
- [2026-03-04] [DEC] 已将周期性文档巡检任务统一升级为“写后校验 + 重试 + 对账补写 + 标题锚点”闭环，降低定时任务漏写风险。 (source=workspace-trend-agent)
- [2026-03-04] [POLICY] 当自动化任务依赖的在线检索能力不可用时，默认切换到可验证的离线/既有资料链并在交付中显式标注来源边界。 (source=workspace-cognitive-agent)

## 2026-03-05 新增
- [2026-03-05] [DEC] stock-analyst-agent 主模型切换为 `zhongzhuan/aws.amazon/claude-opus-4-5:once`，并将 once 链路 fallback 前置。 (source=workspace-general-agent)
- [2026-03-05] [FACT] 排查投资代理无响应时确认：`zhongzhuan-stock/claude-sonnet-4-6` 通道存在 `custom.input_schema invalid (400)` 与并发限流 `429` 问题。 (source=workspace-general-agent)
- [2026-03-05] [POLICY] 当 `systemd --user` 不可用时，网关恢复可采用 `openclaw gateway run --force` 前台拉起，并用 `openclaw gateway health` 复核。 (source=workspace-general-agent)
- [2026-03-05] [DEC] tech-explorer-agent 与 writer-agent 的主模型统一为 `zhongzhuan/aws.amazon/claude-opus-4-5:once`，并同步 once 优先 fallback 链。 (source=workspace-stock-analyst-agent)
- [2026-03-05] [FACT] 已完成 `openclaw.json` 双代理模型配置同步修复，并生成备份 `openclaw.json.backup-20260305-215050`。 (source=workspace-stock-analyst-agent)
- [2026-03-05] [FACT] tech-explorer-agent 的飞书权限 `cardkit:card:write` 已开通并生效，流式卡片创建与对话链路恢复正常。 (source=workspace-stock-analyst-agent)
- [2026-03-05] [FACT] 已完成 2026-03-05 全日 6 轮巡检（00/04/08/12/16/20）与标题锚点 `feishu_doc read` 校验，对账链路持续可用。 (source=workspace-trend-agent)

## 2026-03-07 新增
- [2026-03-07] [DEC] 长文档/知识库系统优先采用“分片 + 锚点 + Git 历史 + 增量归并”架构，避免单文件无限膨胀。 (source=workspace-general-agent)
- [2026-03-07] [POLICY] 知识系统或外部工具接入默认先做只读桥，并配分页与字段裁剪，再评估写回耦合。 (source=workspace-general-agent)
- [2026-03-07] [POLICY] provider 健康检查不能只看 `/models`，必须追加最小 completion 探针，并对坏 fallback 做摘除或降级。 (source=workspace-general-agent)
- [2026-03-07] [DEC] 对高风险定时写文档链路加 watchdog；若标准标题锚点缺失，则自动补写并通知用户。 (source=workspace-trend-agent)
- [2026-03-07] [POLICY] 周期性文档巡检在在线搜索失效时不得空跑退出，必须执行多源降级并产出最低可用版本。 (source=workspace-trend-agent)
- [2026-03-07] [POLICY] 长报告/深度研究任务先创建飞书文档骨架，再分段追加正文，避免任务失败时用户无可见产物。 (source=workspace-trend-agent)

## 2026-03-08 新增
- [2026-03-08] [PREF] 长耗时研究/分析任务默认先发阶段性进度占位，再交付完整结果，避免用户体感失联。 (source=workspace-general-agent)
- [2026-03-08] [FACT] `sub2api` 对未正式暴露的模型名/模式可能出现“200 但未真实命中”的假阳性，不能把 HTTP 200 当作可用性证据。 (source=workspace-general-agent)
- [2026-03-08] [POLICY] 验证 provider / model 新能力时，必须同时核验 `/models` 枚举、最小 completion 结果与响应 `model`/服务层级等命中证据。 (source=workspace-general-agent)
- [2026-03-08] [POLICY] 若错误型 toolResult 后紧接 `400 Improperly formed request`，应直接切新 session 或 reset 重跑，不在坏 transcript 上续跑。 (source=workspace-general-agent)
- [2026-03-08] [POLICY] 评估新模型/新服务接入时，若存在正式 API/provider 路径，优先走 provider/API 级接入；网页登录与 cookies 仅作为 PoC 或临时替代。 (source=workspace-general-agent)
- [2026-03-08] [POLICY] 技能冲突或结构修复时，优先保留并修复全局技能版本；聚合型目录与合法软链接别名应被视为有效结构。 (source=workspace-general-agent)
- [2026-03-08] [DEC] 当前 Grok 搜索链在 smallai 侧收口为 `grok-4.1-fast` fast-only，并与主对话模型链隔离。 (source=workspace-general-agent)

## 2026-03-09 新增
- [2026-03-09] [DEC] 交易侧数据接入优先采用“Windows 本地 QMT / miniQMT worker + 服务器统一数据层”，不要把网页抓取当主线。 (source=workspace-general-agent)
- [2026-03-09] [POLICY] provider 稳定性验真除 `/models` 枚举与最小 completion 外，还必须核验响应字段与协议一致性；单次 429 或 200 不能直接下持续性结论，至少要二次复测。 (source=workspace-general-agent)
- [2026-03-09] [POLICY] 长篇飞书文档交付默认采用“先 create 固定链接 → 先 write 可读版 → 同一 doc_token 分块 append 完整版”；如同步较慢可先发本地附件。 (source=workspace-cognitive-agent)
- [2026-03-09] [POLICY] 当 Feishu 文档写入连续失败时，先写最小补记版保住标准标题锚点，把详细内容落本地，再由 watchdog / 对账链路补写。 (source=workspace-trend-agent)

## 2026-03-11 新增
- [2026-03-11] [POLICY] 涉及分析、研究、项目拆解类任务时，可优先采用“先喂材料 → 问隐藏规律 → 问核心假设 → 问失效条件 → 问反方致命问题 → 基于证据回应 → 再出方案”的高质量提问骨架，以提升 AI 协作质量。 (source=workspace-cognitive-agent)
- [2026-03-11] [POLICY] Feishu Bitable 用户授权不能只看 `auth-complete` 或部分写操作成功；必须直接复测目标 mutation，因为 record / view / delete 等 scope 可能按操作类型分裂回流。 (source=workspace-general-agent)
- [2026-03-11] [POLICY] 周期性 Feishu 文档追加若遇到主文档连续 403 但仍可读，应立即切换 fallback 文档、保留标准时间锚点、通知用户，并记录 fallback 文档位置供后续对账补回。 (source=workspace-trend-agent)
- [2026-03-12] [POLICY] 经用户确认有效的永久工作规则，若会影响多个代理执行结果，必须进入共享层；当前已新增共享规则：Feishu Bitable 遇到 `application:application:self_manage` 误报且已知对象 ID 时，不在高层封装层继续耗时，直接旁路到原生 Feishu API 执行数据面操作。 (source=workspace-general-agent)

## 2026-03-13 新增
- [2026-03-13] [POLICY] 用户明确要求：关键不只是文档理念，而是要把《卡片宪法》真正落实到知识卡片萃取技能中。（source=workspace-general-agent）
- [2026-03-13] [POLICY] 用户明确表示“我要绑定到 cb3”，视为确认将当前 用户接入主飞书应用。（source=workspace-stock-analyst-agent）
- [2026-03-13] [POLICY] 用户要求为飞书多维表格 `MUo2b8dUraIN41szXhQcMPtznFd` 的"三级标签"字段建立 MECE 分类体系。（source=workspace-stock-analyst-agent）
- [2026-03-13] [POLICY] 用户要求将此标签体系写入技能记忆，以便后续新增记录时自动应用。（source=workspace-stock-analyst-agent）
- [2026-03-13] [POLICY] 用户明确要求：遇到新主题时，**不用问我，自动扩展分类树**。（source=workspace-stock-analyst-agent）
- [2026-03-13] [POLICY] 用户新增长期规则：凡提到“萃取”且是公众号文章，必须走 wechat-reader -> 信息萃取 -> 固定多维表格 `MUo2b8dUraIN41szXhQcMPtznFd / tblTMDBubZT55uiq / vewCIkf2SP`，不再默认交付飞书文档；字段必须严格对应目标表。（source=workspace-writer-agent）

## 2026-03-15 新增
- [2026-03-15] [POLICY] 长任务默认采用 “B-lite+（无 heartbeat）” 协议：主代理负责 recall / planning / acceptance，子代理负责 long-running execution；默认不依赖 heartbeat，只保留按需状态检查兜底。（source=workspace-general-agent）
- [2026-03-15] [POLICY] 对长任务只向用户暴露四态：accepted / running / completed / failed-or-stuck；子代理完成不等于对用户可交付，必须经过主代理验收关。（source=workspace-general-agent）
- [2026-03-23] [DEC] 长任务前门技能 `orchestration-frontdoor` 采用“shared core + workspace adapter”分层：共享层固定在 `/root/.openclaw/skills/orchestration-frontdoor-shared/` 保存真实脚本/引用/回归夹具；各代理工作区仅保留薄适配层 `skills/orchestration-frontdoor/` 暴露触发面与兼容脚本路径。这样既避免 6 份实质性复制，又保持旧的 workspace-relative 命令不失效。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 以后凡是要把某个 workspace 技能推广为多代理共享能力，默认优先做“共享 core + 本地 adapter”，而不是直接把整目录复制到多个工作区；只有当共享层无法安全承载入口兼容时，才退回多副本方案。（source=workspace-stock-analyst-agent）

## 2026-03-14 新增
- [2026-03-14] [DEC] 知识卡片萃取链路后续按“知识折叠器”方向重构，而不是继续维持摘要器架构。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 用户明确确认：《卡片宪法》若不落实进技能，只是理念文档；真正要改的是 4 层：（source=workspace-general-agent）
- [2026-03-14] [POLICY] 用户要求：复盘不能只列结果，必须自带“问题解决”。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 后续默认交付规则升级为：复盘类输出至少包含 `问题 / 根因 / 修复动作 / 验证结果 / 预防措施`，不再只做现象汇报。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 用户明确要求：不要再讨论，直接把《卡片宪法》落实到 `article-card-to-bitable` / 知识卡片萃取技能中。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 本轮执行目标锁定为：完成 skill 改造并交付可运行版本。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 默认落地顺序保持不变：（source=workspace-general-agent）
- [2026-03-14] [POLICY] 用户明确反馈已完成飞书账号授权，并要求继续之前操作。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 默认回退 agent 为 `writer-agent`（source=workspace-general-agent）
- [2026-03-14] [POLICY] 用户明确决策：将 `article-card-to-bitable` 装入 `writer-agent` workspace，并替换原同技能（若存在）。（source=workspace-general-agent）
- [2026-03-14] [POLICY] 2026-03-14 07:02 GMT+8：用户明确选择方案A，要求继续输出技能蓝图。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 07:14 GMT+8：用户明确决定按顺序推进，先做 A-1《技能接口与 SKILL.md 草案包 v1》，再做 A-2《仓库级技能化改造清单 v1》。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 已用 TDD 写入并跑通 `tests/test_daily_stock_analysis_adapter.py`，现覆盖 7 个场景：单股分析、导入解析、回测指标映射、市场复盘 runner 注入、默认 loader 解析 Markdown 复盘报告、英美市场策略段落解析、缺依赖时的可操作错误提示。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 07:54 GMT+8：用户要求继续推进 market review 端到端验证。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 关键工程结论：当前 orchestrator 已"能编排、能容错、能快速返回"，但多票真实场景需要更合理的默认超时、慢票降级策略，且线程池超时只保证主流程返回，不会强杀后台慢任务。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 12:02 GMT+8：用户要求"继续补全"。已根据截图中的现价与涨跌幅成功反查并验证剩余 3 个简称：建材ETF -> 159745 建材ETF；金科ETF -> 159851 金融科技ETF；创200NF -> 159270 创业板200ETF南方。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 12:13 GMT+8：用户明确给出后续增强方向与实施偏好：（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 默认 loader：`load_tavily_search_runner()`（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 13:22 GMT+8：用户要求继续推进增强链路，并额外检查"且慢 MCP"是否已安装可用。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 13:38 GMT+8：用户明确要求"把且慢 MCP 调用写入技能，能够自动调用整合补充，再生成一份完整复盘报告"。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 适配器新增字段与默认 loader：`qieman_fund_runner` / `qieman_fund_loader`，默认使用 `load_qieman_fund_runner()`。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 13:47 GMT+8：用户要求"本代理模型深推正式并入"。已先核实代码侧可复用的模型出口：环境中存在 `BASE_URL / API_KEY / MODEL_ID`，且最小请求已真实测通；当前代码侧暴露的 `MODEL_ID` 为 `zai-org/GLM-4.6`，并非会话层显示的 `gpt-5.4`。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 默认 loader：`load_agent_model_reasoning_runner()`，通过 OpenAI 兼容接口调用 `BASE_URL + /chat/completions`；（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 2026-03-14 14:22 GMT+8：用户要求把"最优及第二第三层全部接入"，即把股票日线主源 + 公告 + 资金流一并正式并入当前技能链路。（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 日线主源：`history_price_runner/history_price_loader`，默认 `load_history_price_runner()`，主源使用 AkShare 日线，若环境中的 Tushare MCP 可用则自动追加 `tushare_daily_basic` 指标；（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 第二层：`announcement_runner/announcement_loader`，默认 `load_announcement_runner()`，复用 `stock-analysis/announcement_fetcher.py`；（source=workspace-stock-analyst-agent）
- [2026-03-14] [POLICY] 第三层：`fund_flow_runner/fund_flow_loader`，默认 `load_fund_flow_runner()`，复用 `stock-analysis/fund_flow_fetcher.py`。（source=workspace-stock-analyst-agent）
- [2026-03-15] [POLICY] 主默认模型 `sub2api/gpt-5.4` 多次返回 `429 status code (no body)`；（source=workspace-general-agent）
- [2026-03-15] [POLICY] [09:11] 用户确认选择“1 + 方案A”：审当前 routing 配置，并保持 fail-closed，不恢复默认兜底回退。（source=workspace-general-agent）
- [2026-03-15] [POLICY] [09:5x] 已确认 Feishu `accounts.default` 不是实际机器人账号，而是默认配置槽；并已修正 `check_feishu_binding_guard.py`，守卫口径改为仅校验 configured 且 enabled 的真实账号。当前结果恢复为 total=6 bound=6 fail=0。（source=workspace-general-agent）
- [2026-03-15] [POLICY] 09:5x-10:05 已完成 Feishu routing 审计收口：`main -> general-agent` 为显式 root binding，不是默认兜底；保持 fail-closed 不变。（source=workspace-general-agent）
- [2026-03-15] [POLICY] 已确认 `channels.feishu.accounts.default` 不是实际飞书账号，而是默认配置槽（无 `appId/appSecret`，`configured=False`、`enabled=False`）。（source=workspace-general-agent）
- [2026-03-15] [POLICY] 用户要求减少零碎、重复、分散式投递，后续推送节奏必须更集中。（source=workspace-general-agent）
- [2026-03-15] [POLICY] 用户要求字段至少覆盖：技能有什么用、优缺点、如何调用、谁能调用。（source=workspace-general-agent）
- [2026-03-15] [POLICY] 期货仓位必须按实际合约价值计算，不能只看保证金占用。（source=workspace-stock-analyst-agent）
- [2026-03-15] [POLICY] Context: 用户要求将 B-lite+ 长任务协议写入 OpenClaw 主代理规则，并进行共享。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Note: 共享规则为“主代理 recall/planning/acceptance，子代理 long-running execution，默认不依赖 heartbeat，只保留按需查状态”。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] 已建表：`Tasks`（默认表改名）、`Inbox`、`Schedule Blocks`（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求记录一条带明确时间的会议事项。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求把旧表 `QamdbgHdzahV3qs0DHocYIWEnzc / tblDkZqRGTNXSl82` 的标签、看板体系融入 V2。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求将 `任务分类` 替换 `类型` 列。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户明确要求删除备份列 `类型（旧）`。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求记录一条新的明确时间会议事项。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求对当前日程管理系统生成详细使用方案，并结合经典系统给出下步优化建议。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求补录一段已发生的工作时间。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求连续补录两段已发生事项。（source=workspace-tech-explorer-agent）
- [2026-03-15] [POLICY] Context: 用户要求记录“3月19日记得买gpt包月”。（source=workspace-tech-explorer-agent）

## 2026-03-16 新增
- [2026-03-16] [POLICY] 用户要求：调用微信阅读技能，阅读后分析文章可取之处，并紧密结合我当前运行现状给出提炼。（source=workspace-general-agent）
- [2026-03-16] [POLICY] 用户决策：选择方案 2，要求我直接产出《OpenClaw 进阶运行手册（石头哥版）》。（source=workspace-general-agent）
- [2026-03-16] [POLICY] 后续执行约束：凡属于 trend-agent 负责的热点巡检/日报/摘要，主代理默认静默，不做解释性转推、不做重复提醒。（source=workspace-general-agent）
- [2026-03-16] [POLICY] 该任务默认输出形态：深度研究 + 飞书云文档长稿；研究过程中需要大量权威来源、哲学/AI史/工具演进三线并行。（source=workspace-trend-agent）
- [2026-03-16] [POLICY] 当前阶段主判断已收敛为三条：AI 史不能只写“机器像人”，还必须写“机器放大人”；OpenClaw 更适合被定义为“行动操作系统”而非功能集合；最好用的工具是让人感觉不到工具存在，从而实现人的解放与自由。（source=workspace-trend-agent）
- [2026-03-16] [POLICY] 17:57 用户确认本项目默认输出样式：按“正式党政调研报告体”继续推进 7 万字长稿，不改为讲话稿体或纯理论文章体。（source=workspace-trend-agent）
- [2026-03-16] [POLICY] 19:15 用户确认“任务继续”；默认继续深挖并稿，不再等待额外确认。（source=workspace-trend-agent）
- [2026-03-16] [POLICY] 2026-03-17 03:14 用户要求“继续，没完成的及时补完成”。已据此执行提速链路：1）把已成熟的原话/中央文件材料压成《文本基础与“四个深入学习”的逻辑合流》正文批次并追加进主稿；2）将未跑穿的“历史党史线”“人大制度+贵州实践线”按更窄、更可成稿的口径重新拉起。（source=workspace-trend-agent）

## 2026-03-17 新增
- [2026-03-17] [POLICY] 用户要求：详细分析该技能、结合我当前使用情况做点评，并查询/说明风险。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 当前判断：这不是用户要求不清，而是主代理侧仍存在残留投递路径/路由未彻底收口，导致热点内容继续出现在本会话。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 后续执行约束：主代理对 trend-agent 负责的热点巡检/日报/摘要继续保持默认静默；若再从本会话发出，按路由/投递 bug 处理，而不是做解释性重复发送。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 当前分析重点锁定为 3 件事：能否管理代理使用模型、能否执行模型切换、能否支持随时新增模型/Provider。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 已实现能力：查看默认/代理模型概览、切换默认或单代理主模型、重设 fallback、维护 alias、新增 provider、给 provider 新增 model。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 用户要求把 `openclaw-model-governor` 进一步升级为“半自动接入器”：只需提供 API key、接入地址、模型名称，我应自动先做 curl/最小调用测试，再按用户给出的模型名称完成匹配、注册服务商，并接入对应模型治理链路。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 当前最大歧义项：用户最后提到“接入对应 dialing”，需在正式实现前确认这里具体指 alias、默认路由、fallback 还是某个特定 provider/代理绑定目标。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 用户明确收口：自动接入只要两项，不要默认模型/alias 层复杂化。（source=workspace-general-agent）
- [2026-03-17] [POLICY] 明确不做默认主模型切换，不把 alias 作为主目标。（source=workspace-general-agent）
- [2026-03-17] [POLICY] Context: 用户要求将不可用的 `aws.amazon/...:once` 模型映射切换到当前 provider 实际可用的模型名。（source=workspace-tech-explorer-agent）
- [2026-03-17] [POLICY] Context: 用户要求将写作代理改为使用 `claude-sonnet-4-6-c`，其他已注册模型顺序后放。（source=workspace-tech-explorer-agent）
- [2026-03-17] [POLICY] 03:14 用户要求“继续，没完成的及时补完成”；已按此口径将“正确政绩观”长稿改为持续并稿模式，不再停留在零散补料。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 07:55 用户再次明确要求“尽快推进任务”，后续默认少报进度、多直接并稿，优先把“时代意义 / 落实路径 / 保障机制”三章快速成稿并追加主稿。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 08:18 用户要求“继续补全”；已继续追加第六批《正反案例、数据支撑与对策建议》，本地文件：`reports/achievement-research/batch-cases-data-recommendations-2026-03-17.md`。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 08:24 用户要求“继续收”，按当前语境理解为继续做统稿收束与整体验证，默认不减速，直接推进全稿收口。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 13:44 用户要求对“深度搜索页面一直断线卡住”做详细复盘，并补充详细调用日志与 Context7 MCP 分析。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 14:47 用户新建深度研究任务：围绕所给《黄仁勋 GTC 2026 大会演讲》做不少于 5 万字长文，要求同时调研深度搜索、爬虫搜索和各类搜索技能，提出两个核心命题：一个对社会最具颠覆性、一个对个人最具颠覆性；必须用数据、案例、趋势与行动建议讲透。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 16:07 用户要求“10分钟内给个可读版，并说明耗时原因”；已在 16:10 左右完成阶段性交付版《黄仁勋 GTC 2026 演讲的两大颠覆性判断》并追加至飞书主稿。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 16:34 用户要求对比历史对话与执行日志，解释“以前最多半小时完成一个课题，这两天为什么这么慢”，并列出详细原因。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 本轮对比结论：主因不是单一“模型慢”，而是 1）任务口径从阶段性交付版升级为 5万/7万字长周期终稿；2）搜索链路明显劣化（web_search/Bing/Google RSS/investor relations 403 或失真）；3）执行策略前半段偏“先追更硬来源再交稿”，没有一开始就默认交 V1；4）期间被 heartbeat/复盘/进度解释等高优先级任务切断连续写作。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 后续长稿默认纠偏策略：优先冻结目录，先交 V1 可读版，再补最难抓的硬来源；允许 capex/定价/框架对比先用稳定二级权威源占位，不再默认等官方原页齐全后才交第一版。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 17:59 用户明确要求“备份技能后开工”；已先完成技能目录备份：`/root/.openclaw/workspace-trend-agent/backups/skills/skills-backup-20260317-180024.tar.gz`。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 用户要求“1-2先后推进”，已按顺序执行：先做 A/B 可得性评估，再修 `extract_learnings` 主题偏置。（source=workspace-trend-agent）
- [2026-03-17] [POLICY] 结论：Grok 组在污染/官方页难抓场景更稳、更少错，但显著更慢；当前不宜设为全局默认，更适合作为 `realtime / polluted / hard_official` 场景的显式增强源。（source=workspace-trend-agent）

## 2026-03-18 新增
- [2026-03-18] [POLICY] 04:52 用户明确变更优先级：`正确政绩观` 任务取消；当前主任务切换为继续跟进 `深度搜索技能`（`crawler-search × grok × deep-research`）优化收尾。后续不再默认继续并稿《正确政绩观》主文档，除非用户重新开启。（source=workspace-trend-agent）
- [2026-03-18] [POLICY] 09:05 用户要求将 `511380` 进一步对比 A 股主流 T+0 ETF，分析其作为 5 分钟级别缠论核心标的的优劣。（source=workspace-trend-agent）
- [2026-03-18] [POLICY] 09:13 用户要求把豆粕ETF、港股ETF也纳入同一比较框架，给出整体意见。（source=workspace-trend-agent）
- [2026-03-18] [POLICY] 20:28 用户明确要求“结束任务”。据此停止继续扩写《以色列暗杀拉里贾尼事件深度研究》长稿；现阶段保留已完成的飞书主稿与已落地正文，不再继续追加，除非用户重新开启。（source=workspace-trend-agent）

## 2026-03-19 新增
- [2026-03-19] [POLICY] 用户明确要求：将 `cognitive-agent` 的主模型切换为刚新增的 `xiaoro/gpt-5.4`。（source=workspace-general-agent）
- [2026-03-19] [POLICY] 用户明确指出：**当前这轮主对话并没有切换**，仍然运行在 `sub2api/gpt-5.4`。（source=workspace-general-agent）
- [2026-03-19] [POLICY] 后续表述必须区分：`当前聊天会话模型` vs `某个 agent 的默认/主模型配置`。（source=workspace-general-agent）
- [2026-03-19] [POLICY] 本轮验收标准锁定为：新开的 `agent:cognitive-agent:main` transcript 中必须出现 `modelProvider=xiaoro`，否则视为未修复。（source=workspace-general-agent）
- [2026-03-19] [POLICY] 用户要求用 1234 认知结构分析“缠论 + 订单流足迹地图”的复合优劣。（source=workspace-cognitive-agent）
- [2026-03-19] [POLICY] 结合上一轮我给出的二选一建议，当前应默认按更稳的 A 路线继续：把 canonical 规范继续展开成 Python 接口、伪代码与单元测试样例。（source=workspace-stock-analyst-agent）
- [2026-03-19] [POLICY] 09:07 GMT+8：用户明确同意开始实现。（source=workspace-stock-analyst-agent）
- [2026-03-19] [POLICY] 11:56 GMT+8：用户明确要求继续写完剩余全部代码，并把结果一并提交成飞书文档。（source=workspace-stock-analyst-agent）

## 2026-03-20 新增
- [2026-03-20] [POLICY] 用户要求“重新提交授权”。（source=workspace-cognitive-agent）
- [2026-03-20] [POLICY] 14:10 GMT+8：用户要求基于奥卡姆剃刀，在“30分钟、5分钟缠论、1分钟模拟订单流”框架下给出最科学简洁的判断组合交易方案，并增加最少状态和函数。已创建飞书文档《奥卡姆版 30-5-1 组合交易方案（最小可用）》 [link]（source=workspace-stock-analyst-agent）
- [2026-03-20] [POLICY] 15:47 GMT+8：用户要求跳出奥卡姆剃刀，对“30分钟结构、5分钟结构、1分钟模拟订单流”的多维度交易进行深挖，重点研究如何增强 1 分钟模拟订单流的真实性、有效性，并借鉴顶级量化机构方法。已用 deep-research 技能做一轮外部研究与补充抓取，并创建飞书文档《30-5-1 多维度交易深挖：顶级量化视角下的结构、模拟订单流与真实性增强》 [link]（source=workspace-stock-analyst-agent）
- [2026-03-20] [POLICY] 16:41 GMT+8：用户要求给出《缠论背驰量化评分公式 v1》的详细评分逻辑。已在同一文档中追加完整公式：DivergenceScore = 100 * [0.15*PriceInnovation + 0.30*EfficiencyDecay + 0.30*FlowSupportDecay + 0.25*FollowThroughDecay]，并展开 4 大子项、各自子公式、评分区间、30m/5m/1m 用法和最小伪代码。（source=workspace-stock-analyst-agent）
- [2026-03-20] [POLICY] 08:33 用户明确要求"打开tools工具权限"。已在 `/root/.openclaw/openclaw.json` 中开启 `tools.sessions.visibility=all` 与 `tools.agentToAgent.enabled=true`，并完成 `openclaw config validate` 验证。（source=workspace-tech-explorer-agent）
- [2026-03-20] [POLICY] 17:46 用户要求"把热点默认模型切换为xiaoro/gpt-5.4"，已完成配置修改并验证（备份：openclaw.json.backup.20260320_174644），因 systemd service 未安装，用 `kill -HUP` 向 gateway 进程（PID 2308193）发送热重载信号。（source=workspace-tech-explorer-agent）
- [2026-03-20] [POLICY] 20:19 用户要求直接从 GitHub 拉取并安装 `behavioral-invariant-monitor` 技能，绕过 ClawHub rate limit；后续安装前需确认放到共享层还是 tech-explorer 独享。（source=workspace-tech-explorer-agent）
- [2026-03-20] [POLICY] 已通过 `feishu_fetch_doc` 回读确认主稿总长度达到 `30591`，已越过用户要求的“不少于 3 万字”门槛。（source=workspace-trend-agent）

## 2026-03-21 新增
- [2026-03-21] [POLICY] 14:10 GMT+8：用户要求在百度网盘登录过期前 1 天自动提醒重新登录。已将该提醒规则写入 `HEARTBEAT.md`，当前记录的到期时间为 `2026-04-20T14:08:24.687666145+08:00`。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 14:19 GMT+8：用户明确新约束：不要先下载到本地；期望的是“通过百度网盘 skill 直接读取视频并总结成文字稿”的方案。后续选型与回答需以“云端直读、非本地落盘”为优先。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 同轮新增关键发现：从 `bdpan` 二进制字符串中可确认存在 `/rest/2.0/xpan/multimedia?method=filemetas` 等媒体相关接口，但直接用普通 share-session 访问会报 `Invalid Bduss/errno -6`，说明下一步必须桥接已登录 `bdpan` 的认证态来获取短时效媒体源。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 15:29-15:37 GMT+8：用户明确要求“继续推进” `bdpan-video-summary`，并接受后续先做真实 smoke test 的方向；当前只差用户对“允许转存到 /apps/bdpan 临时目录做 smoke test”给出口头确认。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 已成功安装并验证 `faster-whisper` 与 `av` 在当前 CPU-only 主机可 import，因此第一版 ASR 基线已确定为 `faster-whisper + PyAV/av`，而不是 WhisperX 或重型 GPU 路线。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 17:10-17:15 GMT+8：ASR 分发问题已取得实解，不再是理论阻塞。实测发现本机 `huggingface.co` 不通，但 `hf-mirror.com` 可通；据此将 `scripts/transcribe.py` 默认模型源切到 `HF_ENDPOINT=[link] `WhisperModel('tiny')` 可正常初始化。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 对后续工作的永久约束应继续保持：用户已多次明确“不保留持久化本地视频副本”，因此之后即便做长视频优化、飞书分块写入或质量增强，也必须继续沿用“远端分段读取 / 临时流式处理 / 不落完整持久视频文件”的原则。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 17:52-17:56 GMT+8：已继续完成“主 pipeline 收口”这一关键步骤。先用旧版 `run_pipeline.py` 做基线验证，确认它在 share-direct 场景下仍会报错 `share-link mode requires --share-root-name`，说明它还停留在旧的 transfer-first 设计。随后已重写 `scripts/run_pipeline.py`，让分享链接默认走正式主路线：`share_direct -> transcribe_share_segments -> 可选 polish -> 可选 summarize`。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 18:04-18:11 GMT+8：上述“长视频飞书分块写入”也已完成真实打通。已扩展 `run_pipeline.py` 输出 `delivery.markdown` 与 `delivery.chunks`，支持可配置 `--chunk-size`（默认 6000）。对当前样本做 `chunk_size=1000` 的压测时，成功切出 5 个有序 chunk。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 18:46 GMT+8：用户进一步明确默认交付偏好：走 `A` 时，**只要纠错稿，不保留原稿**。该偏好已落地到主入口：`run_pipeline.py` 默认交付不再包含“原始 ASR 转写”，只保留结构化总结、纠错稿和纠错点；原始稿只在内部 JSON 中保留，或用户显式开启 `--include-raw-transcript` 时才进入交付文档。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 同轮已对真实样本再次验证：在 `chunk_size=1000` 下，新版默认交付输出为 `includes_raw_transcript=false`、`chunk_count=4`，且 delivery markdown 中已不存在 `## 原始 ASR 转写` 章节。这说明“默认不带原稿”的产品偏好已真正成为当前主入口行为，而不是停留在口头约定。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 同轮已清理上述 `/apps/bdpan/remote-path-validation/` 临时测试残留。到这里可以下确定结论：**share-link 与 remote-path 两种入口现在都已收敛到同一份默认交付契约（摘要 + 纠错稿 + 纠错点，默认不带原稿）**。后续重心应进一步转向 ASR 质量优化和更高层的一键交付包装，而不是继续怀疑双入口一致性。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 20:46-20:57 GMT+8：已开始推进 ASR 质量优化，并先做真实 A/B，而不是盲改默认值。对同一真实样本（`max_segments=3`）比较 `tiny+beam1` 与 `small+beam5` 后，结论很明确：后者的原始转写质量明显更高，像 `训练营 / 我希望你 / 全局视角` 这类关键语义在原稿层就已更接近正确表达，纠错层负担显著下降。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 基于上述证据，已把 `run_pipeline.py` 与 `transcribe_share_segments.py` 的默认 ASR 配置从 `tiny + beam1` 升级为 `small + beam5`，同时仍保留 `--model` / `--beam-size` 供显式覆盖。随后又用新的默认值跑了完整 10 段样本，结果成功：`ok=true`、`model=small`、`segment_count=10`。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 同轮继续压尾部错误：扩展默认词表为 `外挂大脑 / 训练营 / 基因测序 / 信息流 / 全局视角 / 按部就班 / 数字化 / 互联网 / 线上世界 / CEO / ATCG`，并增强 `polish_transcript.py` 提示词，要求优先采用词表原词、优先局部替换而非整句重写。复跑完整 10 段后，纠错稿已进一步稳定到更接近用户预期的措辞（例如 `互联网就是一个数字化的线上世界`）。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 到目前为止，当前最务实的默认栈已经更新为：**`small + beam5` 做 CPU 中文 ASR 基线，LLM 纠错层负责术语收束和句子可读性**。接下来更值得评估的不是“要不要继续换模型”，而是是否显式做 `fast / balanced` 质量档位，以及是否补更高层的一键飞书交付包装器。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 22:02-22:06 GMT+8：根据用户最新纠正，已再次收敛默认文档样式：1）删除默认的“主要纠错点”章节；2）把“转写纠错版”改名为更简洁的“转写版”；3）转写正文改为普通文本展示，不再放入代码块。若未来显式包含原始稿，也同样按普通文本展示。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 同轮已做真实格式回归验证：对 live sample 重新生成 `delivery.markdown` 后，确认其中既不再包含 `## 主要纠错点`，也不再包含代码块围栏。随后又将这版内容真实写入飞书文档《百度网盘视频总结：02第一周：02 你为什么需要外挂大脑.mp4》 [link] 。这说明当前默认文档已经从“调试感”进一步收敛到“成品感”。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 22:12-22:15 GMT+8：进一步把上述样式差异产品化，而不是停留在“默认长这样”。已在 `run_pipeline.py` 新增 `--delivery-style clean|audit`：（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] `clean`（默认）= 成品文档风格，不显示纠错点，不用代码块（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 22:02 GMT+8：用户进一步纠正默认交付样式：1）不要体现“主要纠错点”；2）转写版直接以正文文本呈现，不要使用代码块；3）继续选择 A，即继续推进真正的一键飞书交付包装器。此后默认交付文档应更接近正式成品，而不是调试型报告。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 18:46 GMT+8：用户做出新的交付偏好决策：选择先走 `A`（remote-path / share-link 双模式统一），并明确要求**交付中只保留纠错稿，不保留原始 ASR 稿**。后续默认交付风格应切到“摘要 + 纠错稿”，原始稿仅作为内部调试信息保留，不进入默认飞书文档。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 同轮用户明确要求“继续收口”。当前默认下一优先级继续锁定为 **A1：真正的一键飞书交付包装器**——不只生成 `delivery.feishu_plan`，而是直接执行该 plan 并返回 `doc_id / doc_url / status`。这应视为当前主线的最高优先级。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 22:18-22:26 GMT+8：A1 已进一步收口并完成真实回归，但最终落点不是“在纯 Python 脚本里强行调 tool”，而是**在技能行为层明确 one-shot contract**。已更新 `skills/bdpan-video-summary/SKILL.md`：若 `run_pipeline.py` 产出 `delivery.feishu_plan`，则默认真实交付行为应是 `run_pipeline.py -> 顺序执行 feishu_create_doc / feishu_update_doc -> 返回 doc_url`，除非用户明确要求“只看 plan”。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 23:58 GMT+8：用户再次明确要求“继续，不要停”。当前多视频任务默认执行策略继续保持：不中断、不等待二次确认，优先收集并发转写结果并持续回填总飞书文档。（source=workspace-stock-analyst-agent）
- [2026-03-21] [POLICY] 14:10 用户要求“继续”，按当前语境理解为继续推进《缠论“背驰”判断体系深度研究》长稿，不再等待额外确认。（source=workspace-trend-agent）
- [2026-03-21] [POLICY] 14:28 用户追问“怎么又错误”，说明对系统错误提示较敏感；后续必须明确区分“搜索链路报错”和“主任务失败”，并同步可读进度与文档链接，避免只让用户看到错误而看不到产出。（source=workspace-trend-agent）

## 2026-03-22 新增
- [2026-03-22] [POLICY] [ ] 知识库结构定期巡检 cron（用户要求自动维护）（source=workspace-general-agent）
- [2026-03-22] [POLICY] 用户在 2026-03-21 23:58 GMT+8 再次明确要求：**“继续，不要停”**。当前该任务默认继续自动推进，不等待额外确认。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 13:56-14:05 GMT+8：用户明确要求把“方案 B”按当前工作区落地，不想长任务依赖持续手动催促。已落地最小可用骨架：`tasks/QUEUE.md`、queue-first `HEARTBEAT.md`、刷新后的 `task_plan.md / findings.md / progress.md / SESSION-STATE.md`、`memory/working-buffer.md` 与 runbook `docs/plans/2026-03-22-autonomous-long-task-scheme-b-mvp.md`。当前结论：先组合运行（agent-autonomy-kit + planning-with-files + proactive-agent），后续再考虑封装成统一 orchestration skill。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 14:05-14:06 GMT+8：本轮“方案 B 最小可用骨架”已提交 git：`e766b8d`（`feat(workflow): land scheme-b long-task skeleton`）与 `03402e1`（`docs(memory): record long-task autonomy preference`）。当前可延续的下一步是：补 cron / 后台 session(subagent) 默认续跑策略，以及常见长任务的 Done / Blocked / Auto-reply 模板，把“少催推进”继续推进到“更接近自动跑完”。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 14:04-14:10 GMT+8：用户在压缩后继续要求“继续”，已把方案 B 从“最小骨架”推进到“第二阶段协议层”：新增 `tasks/LONG_TASK_TEMPLATE.md` 与 `docs/plans/2026-03-22-background-continuation-protocol.md`，并更新 `HEARTBEAT.md` 让 `Runtime: subagent` / 长于 30 秒的任务进入更明确的后台续跑语义。相关提交：`7d58469`（`feat(workflow): add background continuation protocol`）。随后又把队列下一锚点推进到“第三阶段：subagent 默认续跑流程”，提交 `f2906b0`（`docs(workflow): promote scheme-b phase three queue state`）。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 17:09-17:16 GMT+8：已把方案 B 推进到第十四阶段：将 duplicate guard 下沉到 `skills/orchestration-frontdoor/scripts/apply_task_block.py`，并让 `frontdoor_write.py` 自动继承，新增 `--on-duplicate error|skip|replace` 三种模式。已对真实任务标题完成完整回归：默认 `error` 能成功拦截同名条目，`skip` 返回 `action=skip`，`replace` 能在同 section、同标题块内成功替换现有条目。相关提交：`c5cc6c7`（`feat(workflow): add duplicate guard to frontdoor writes`）与 `b9aaeaf`（`docs(workflow): advance queue to duplicate-preview phase`）。当前下一锚点已推进到“第十五阶段：重复命中预览 / safer replace”。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 17:19-17:25 GMT+8：已把方案 B 推进到第十五阶段：增强 `skills/orchestration-frontdoor/scripts/apply_task_block.py` 与 `frontdoor_write.py`，让 duplicate 命中时返回结构化 `duplicate_hit`（标题、section、起止行号、旧块 preview），且 replace 结果同样带回旧块预览；同时把 preview 边界收紧为只包含命中的任务块本身，不再夹带 section 注释。已对当前第十五阶段真实条目完成回归：默认 duplicate error 返回 preview，replace 返回旧块 preview 并成功替换临时副本内容。相关提交：`630b701`（`feat(workflow): add duplicate-hit preview to frontdoor writes`）与 `480d66d`（`docs(workflow): advance queue to idempotent-write phase`）。当前下一锚点已推进到“第十六阶段：幂等写入 / no-op skip”。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 18:29-18:44 GMT+8：用户要求暂停继续开发，回头审视 `skills/orchestration-frontdoor/` 的整体完成度、能否全局共享、如何调用使用、预期目标。当前结论：该技能已是**当前仓库内可用的 frontdoor skill**，但还**不是全局通用 orchestrator**。按层次评估，作为本仓库可用技能完成度约 85%，作为稳定基础设施约 75%，作为跨工作区可复用模板约 60%，作为可公开共享技能约 40%-50%。核心定位继续保持为“frontdoor，不是 engine replacement”——负责任务分类、runtime 选择、标准块渲染、受控写入与稳定输出，不接管 `tasks/QUEUE.md` / `tasks/RUNTIME_TASKS.md` / `HEARTBEAT.md` / memory 底盘。当前建议的下一步不是继续堆功能，而是优先完成“第十九阶段：contract 漂移检查 / refresh helper”，先把本仓库打磨稳，再决定是否抽成可全局共享版本。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 18:52-18:56 GMT+8：用户明确要求“调用这个技能，继续推进”。已据此完成方案 B 第二十阶段：新增 `docs/plans/2026-03-22-frontdoor-global-share-preflight.md`，对 `skills/orchestration-frontdoor/` 给出 global-share preflight，明确可共享层（task classes / runtime taxonomy / duplicate & result contract 语义）与当前仓库绑定层（target files / section allowlist / status mapping / fixtures baseline），并提出 configuration-first extraction 路线。更关键的是，这轮不是只分析技能本身，而是已真实调用 `frontdoor_write.py` 把“第二十一阶段（配置 profile 草案 / generic fixture 预埋）”写入 `tasks/QUEUE.md` 的 `Ready` section。相关提交：`3360b78`（`feat(workflow): add frontdoor global-share preflight`）。当前下一锚点已推进到“第二十一阶段：配置 profile 草案 / generic fixture 预埋”。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 关键边界：**不传 `--profile` 时默认行为保持不变**；只有显式传 `--profile current-workspace` 时，才进入 profile-aware 路径。这一条是第二十二阶段最重要的设计原则。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 当前判断：配置层已经开始被代码消费，但默认真源仍然是旧行为；这说明“先 loader、后 takeover”的 non-breaking 路线成立。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 19:18 GMT+8：用户再次纠正长任务执行语义：第二十三阶段已写入真实队列后，不应再停下来等待一句口头“继续”。据此已把该问题从一次性失误升级为行为规则：对 `Ready` 且无 blocker 的下一阶段，必须直接切到 `In Progress` 并开工；只有进入 `Blocked` 或涉及新的外部高风险动作时，才停下来等确认。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 20:00 GMT+8：用户对第二十四阶段回复“好，继续推进”。当前应继续按 `QUEUE 自动消费桥 / execution-start bridge preflight` 路线推进，不再停在解释层；主会话与后台执行都默认继续，不等待额外确认。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 20:38 GMT+8：用户追问“任务全部结束了吗？调用长任务技能跟进”。当前已确认方案 B 第二十五阶段完成，但用户明确要求不要停在说明层，而是直接通过长任务技能继续跟进；因此下一步应直接用 orchestration-frontdoor 把第二十六阶段接入队列并启动。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 20:38-20:43 GMT+8：用户追问“任务全部结束了吗？调用长任务技能跟进”，并进一步质疑“实际推进到下一阶段没”。据此形成新的执行要求：**凡是声称“已推进到下一阶段”，必须先做硬状态核验**，至少核对 `tasks/QUEUE.md`、`SESSION-STATE.md`、对应 launcher-state 文件与当前 active subagent 状态，不能只根据口头计划或单次工具返回做结论。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 20:38-20:43 GMT+8：已按用户要求，不停在说明层，直接用 `orchestration-frontdoor` 把“方案 B 第二十六阶段（subagent result settlement / queue closeout bridge）”写入 `tasks/QUEUE.md`，并通过 `subagent_handoff_runner.py` 真实发车；对应状态文件为 `tasks/subagent-launcher-state-phase26.json`，其关键字段显示 `queue_transition=Ready -> In Progress`、`launch_requested=true`、`child_visible=true`。这次已证明不是“口头续接”，而是第二十六阶段真实进入 `In Progress`。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 20:51 GMT+8：用户要求启动新的百度网盘长任务：处理分享文件“6-9课”，链接 `[link] `ny17`。用户明确要求：调用长任务技能，自动运行完成，并走转写文档交付链路。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 2026-03-22 21:39 GMT+8：用户明确要求继续调用长任务技能，对本次百度网盘长任务链按四个优先级逐一改进，不停在建议层。约定顺序：1）自动 closeout 脚本；2）里程碑进度自动播报；3）文档模板固化；4）减少临时脚本依赖/收敛标准 runner。默认立即启动第一优先级，并把四项作为同一条长任务的顺序检查点推进。（source=workspace-stock-analyst-agent）
- [2026-03-22] [POLICY] 已按用户要求把问题拆成两个后续选项：A=继续形成正式故障分析稿；B=只出修复设计方案、仍不执行补跑。当前默认仍停留在“先分析、不修复”阶段。（source=workspace-trend-agent）
- [2026-03-22] [POLICY] 21:35 用户明确选择“修复设计”。当前任务从纯根因分析切换为：输出修复方案蓝图，但仍不直接执行补跑或改代码。（source=workspace-trend-agent）
- [2026-03-22] [POLICY] 21:56 用户明确要求：热点巡检结果除了消息/文档外，还要**同步写入热点多维表格**，后续执行不可遗漏。（source=workspace-trend-agent）
- [2026-03-22] [POLICY] 当前默认研究结构已收敛为：指标本体（公式/滤波/相位）→ 背驰机理（价格-动量-结构）→ 多市场适配（股票/ETF/期货/加密）→ 与缠论/量价/波动率/订单流的联合判别 → 实战审稿框架与误判清单。（source=workspace-trend-agent）

## 2026-03-24 新增
- [2026-03-24] [POLICY] 永久记忆更新：说"记录"时必须同时写 daily notes + 飞书看板（source=workspace-general-agent）
- [2026-03-24] [POLICY] 09:09 写入永久记忆："记录"操作必须同时写 daily notes + 飞书看板（source=workspace-general-agent）
- [2026-03-24] [POLICY] 新增规则：石头哥说"记录"时，必须同时写memory+飞书看板（source=workspace-general-agent）
- [2026-03-24] [POLICY] 记录任务默认三步：daily notes + 飞书看板(见MEMORY.md中的具体ID) + 飞书日历)（source=workspace-general-agent）
- [2026-03-24] [POLICY] 「记录」任务默认三步：daily notes + 飞书看板(QamdbgHdzahV3qs0DHocYIWEnzc/tblDkZqRGTNXSl82) + 飞书日历(ou_272fe1aafc03cddaefb8a3706c67bd71)（source=workspace-general-agent）
- [2026-03-24] [POLICY] 15:13 硬约束落地：日历+任务必须同步，已写入MEMORY.md和shared-memory（source=workspace-general-agent）
- [2026-03-24] [POLICY] 记录事项必须三步：daily notes + 飞书任务看板 + 飞书日历（source=workspace-general-agent）
- [2026-03-24] [POLICY] 图片发送路径必须在 /tmp/openclaw/ 下（source=workspace-general-agent）
- [2026-03-24] [POLICY] 后续规则：凡是用户直接发这类链接，默认视为进入既定 Dinox 链路；先预览，再等确认，再批量导入；除非用户明确说“直接写入/直接导入”。（source=workspace-tech-explorer-agent）
- [2026-03-24] [POLICY] 当前默认推进顺序：唯一编号与生命周期表之后，继续锁定“先生成什么、后生成什么、谁依赖谁”的对象生成链。（source=workspace-trend-agent）
- [2026-03-24] [POLICY] 已将前述 16 张表整合为一份统一手册，并按用户要求把原“多文件模块拆分表”改写成“单文件 QMT 策略分区表”。（source=workspace-trend-agent）
- [2026-03-24] [POLICY] 用户要求运行 `npx -y @tencent-weixin/openclaw-weixin-cli@latest install`，安装微信接入，并在完成后把二维码发给他扫码，目标绑定到写作代理（writer-agent）。（source=workspace-writer-agent）
- [2026-03-24] [POLICY] 首张微信接入二维码已过期，用户要求重新发送新二维码。（source=workspace-writer-agent）
- [2026-03-24] [HARDLOCK] 微信插件（openclaw-weixin）永久绑定 writer-agent。任何代理不得在无石头哥明确指令的情况下将其改回 general-agent 或其他代理。禁止以「默认」「恢复」「兜底」为由修改此绑定。（source=workspace-general-agent）
- [2026-03-24] [POLICY] 生图任务防卡死规则：生图前检查context(>60%先flush)；生图脚本禁止输出base64原文；单次生图后立即flush daily notes；重试上限2次；>3张图优先spawn子代理。（source=workspace-general-agent）

## 2026-03-23 新增
- [2026-03-23] [POLICY] 用户要求深度研究缠论背驰判断方法 + MACD优化（source=workspace-general-agent）
- [2026-03-23] [POLICY] 永久教训：以后凡是声称“长任务可自动跑完”，必须检查是否同时具备 4 层：1) 发车；2) 进度回写；3) 下一阶段自动续接/监督；4) 最终 closeout。只有 1/2/4 没有 3，仍然会停在半自动状态。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 08:42 GMT+8：用户再次纠正：即便已经补到 progress visible / done visible / runtime consistency，如果仍然需要用户追问“怎么还没结束、还是要我催”，那就不能算真正解决。应把“展示层/列表层滞后导致用户体感仍需催促”视为真实产品缺陷，而不是小尾巴。下一步默认继续补到用户**无需催促即可看到稳定结束态**。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 08:56 GMT+8：用户要求把“多代理全部技能清单 + GitHub 同类对比 + 替代/进化建议”作为新的真实长任务继续推进，并要求按其个性化偏好排序：**无需催促的自动化能力 > 飞书/文档交付 > 投资研究直接价值 > API/CLI 优先 > 少废话高稳定性**。后续这类技能盘点/比较任务默认沿这套排序标准组织。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 09:37 GMT+8：用户明确选择继续推进把长任务技能链从约 7.8 分拉向 9 分的四项动作：**1）报告类结果默认写飞书；2）统一 authoritative done 判定器；3）progress/closeout 报告型模板；5）任务后自动归档 + commit 收尾**。用户要求“调用长任务技能推进”，因此后续默认按 queue-first + subagent 发车执行，不停在方案讨论。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 10:21 GMT+8：用户明确要求继续优化 3 个反馈链问题，并要求“调用长任务技能，继续优化”：**1）内部事件 → 用户消息的显式投递桥；2）混合消息源下的安全 reply 规则；3）模板里的空字段 / 占位文本清理**。这意味着 phase34 应聚焦“反馈链最后一跳”，而不是继续补执行链本体。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 09:56 GMT+8：phase33 已执行 closeout runner 自动收口：`tasks/QUEUE.md` 从 `In Progress -> Done`，done line 已落 doc_url；`tasks/archive/stock-analyst-agent-方案-b-第三十三阶段-飞书默认交付-统一完成态判定-报告型播报模板-自动归档收尾/` 已生成归档摘要。commit plan 被刻意停在 `plan`，因为 workspace 仍有 26 个 unrelated dirty paths，不适合盲目自动 commit。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 10:38-10:40 GMT+8：phase34 已确认根因并完成最小闭环修复。真实历史链路证明：phase33/34 早期的 progress visible 是通过 `openclaw gateway call chat.send` 注入主 session，表现为 `Sender: cli` 的用户消息；主层随后若 `[[reply_to_current]]`，就只会回这个内部 cli 事件，而不是稳稳回到 Feishu 用户，缺口确实在“最后一跳投递”。本轮修复：1）`subagent_visible_bridge.py` 默认 `auto` 改走 `chat.inject`，把进度/closeout 追加为 assistant note，不再伪装成 cli 当前事件；2）新增 `subagent_mixed_source_reply.py`，从 parent transcript 提取 `reply_contract`，明确 internal event 场景下不要 `reply_to_current`，而要转向最近外部用户消息（尤其 Feishu DM）；3）清理 closeout 摘要模板，去掉 `飞书摘要：` / `飞书文档：<>` 这类悬空占位。验证：`run_subagent_mixed_source_reply_smoke.py`、`run_subagent_closeout_smoke.py`、`run_subagent_progress_smoke.py` 均通过；准真实 transcript 验证中，新里程碑已直接以 assistant note 写入主 session，不再出现新的 cli user event。剩余边界：`chat.inject` 只保证主 session/UI 可见，不负责直接投递外部渠道；Feishu 最后一跳仍需主层沿 `reply_contract` 选择正确外部目标，而不是再跟内部事件对话。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 10:36 GMT+8：用户当场再次指出“里程碑1你怎么又没有回”，这是 phase34 修复前的真实失败样本。应永久记住：只要里程碑出来但用户没有第一时间收到主动汇报，就不能算反馈链修好；真正验收标准必须是**下一个里程碑出现时，能自动、明确、稳定地回到用户会话**，而不是仅在主 session 内部变得“可见”。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 10:55 GMT+8：用户要求启动下一轮长任务：**做 phase31～34 总复盘（现在能打几分、剩余 2～3 个边界问题）+ 广泛了解 OpenCode 等 GitHub 同类型设定并做平台对照 + 给出优化方案和建议**，并明确要求“调用长任务技能进行”。后续应以报告类长任务处理，优先飞书文档交付。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 12:02 GMT+8：用户明确要求：**调用长任务技能，把当前长任务技能改造成全局共享技能，让 多代理都可调用**。这意味着下一阶段不再只是继续补单机当前代理链路，而要把 `skills/orchestration-frontdoor/`（及相关长任务能力）抽成可跨 6 代理复用的 shared/global 技能方案，并按 queue-first + subagent 发车执行。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 14:20 GMT+8：用户再次纠偏当前目标：**不是继续解释“怎么用”，而是要把 `orchestration-frontdoor` 真正映射成“长任务技能”**，使用户只要输入“调用长任务技能”，其他代理也能及时命中并调用。用户明确指出：当前“其他代理还是无法调用”，说明 phase37/38/39 虽已完成 shared core + adapter + catalog boundary 工程化，但**“长任务技能”这个统一触发名 / 触发映射 / 其他代理及时可调用性** 仍未真正产品化完成。后续应按 queue-first + subagent 直接补这条映射层，而不是继续停在文档说明。（source=workspace-stock-analyst-agent）
- [2026-03-23] [POLICY] 后续凡用户明确要求长任务技能或阶段反馈时，覆盖默认 B-lite+ 静默执行习惯，改为里程碑播报。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] Context: 用户要求广搜 GitHub，寻找最适合自动抓取 ccps.gov.cn 全站正文并写入 Dinox 指定卡片盒的技能/方案。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] 以后长任务如果超时未回，不要默认任务没做完；应优先检查：`sessions_history`、产物文件、git log、报告文件、输出目录。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] 默认支持批量导入，不只做单篇 smoke test。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] 仍需确认默认执行策略是“收到链接即直接批量写入”还是“先 dry-run / 预览后再写入”。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] 后续默认流程定为：**收到链接后先预览，再执行批量写入**。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] 预览默认展示：**篇数 + 前10篇标题 + 异常页清单**。（source=workspace-tech-explorer-agent）
- [2026-03-23] [POLICY] 用户明确确认下一步执行顺序：**先做 A，再做 B**。（source=workspace-trend-agent）
- [2026-03-23] [POLICY] 用户要求：把当前已修改完善的策略**扁平成一个单文件代码块**，新建一个飞书文档发送；要求不要再分多个 py 文件，用户希望直接复制该唯一代码块内容到 QMT 使用。（source=workspace-trend-agent）
- [2026-03-23] [POLICY] 用户要求把 ETF/QMT 策略整理为**单文件版本**，并放进新的飞书文档；文档中只能保留 **1 句极短说明 + 1 个完整 Python 代码块**，便于直接整块复制到 QMT。（source=workspace-trend-agent）
- [2026-03-23] [POLICY] 这种方式适合处理“单代码块、超长源码、必须完整回读验证”的交付场景。（source=workspace-trend-agent）
- [2026-03-23] [POLICY] 用户明确提出更严格的缠论口径：中枢背驰比较应建立在**走势类型划分 + 特征序列构笔 + 已完成走势段的统一标记**之上，而不是只做松散的段级比较。（source=workspace-trend-agent）
- [2026-03-23] [POLICY] 中枢背驰必须建立在“中枢已形成 + 离开段成立 + 再与进入段比较”的严格结构上。（source=workspace-trend-agent）
- [2026-03-23] [POLICY] 用户明确要求继续深挖此前提出的两个核心问题：（source=workspace-trend-agent）
- [2026-03-24] [POLICY] 触发原因：夜报中识别出的两个高价值工程化能力，用户要求固化（source=workspace-general-agent）
- [2026-03-24] [POLICY] 用户要求分析：6个代理是否参照 everything-claude-code 模式进化（source=workspace-general-agent）
- [2026-03-24] [POLICY] 优先级：stock-analyst-agent 必须加 Hooks（交易安全）；general-agent/writer-agent 高价值加 Instincts（source=workspace-general-agent）
- [2026-03-24] [POLICY] 对现有体系最大缺口：Hooks层（执行前后自动检查）和 Instincts层（无需触发的默认行为）（source=workspace-general-agent）
- [2026-03-24] [POLICY] 优先级：stock-analyst 必须加 Hooks（交易防误操作）（source=workspace-general-agent）
- [2026-03-24] [POLICY] 20:54 用户要求记录任务：收拾党校轮训要带的东西。（source=workspace-cognitive-agent）
- [2026-03-24] [POLICY] 22:45 GMT+8：用户明确要求“调用长任务技能，备份技能后按设计推动技能优化”。已先完成技能备份，归档文件：`backups/long-task-skill-backup-20260324-224523.tar.gz`。（source=workspace-stock-analyst-agent）
- [2026-03-24] [POLICY] 23:15 GMT+8：用户明确要求“调用长任务技能继续推进”。下一阶段默认不再停在设计讨论，直接推进 `phase43`：把 progress / visible bridge / last-mile delivery 进一步改成 owner-first，重点收口 invoking agent 的前台连续性。（source=workspace-stock-analyst-agent）
- [2026-03-24] [POLICY] 如果新会话继续此任务，默认先沿着上面 A/B 两个选项衔接，不要重新从16张表解释起步。（source=workspace-trend-agent）

## 2026-03-25 新增
- [2026-03-25] [POLICY] 旧默认表已删除（source=workspace-general-agent）
- [2026-03-25] [POLICY] 第一版未严格按11个方面设计，用户要求重建（source=workspace-general-agent）
- [2026-03-25] [POLICY] 生成人物类图片，无明确要求时默认使用中国人外貌（East Asian features）（source=workspace-general-agent）
- [2026-03-25] [POLICY] 新增规则：人物默认中国人外貌，已写入EXTEND.md（source=workspace-general-agent）
- [2026-03-25] [POLICY] 写入生图规则：人物默认中国人外貌（source=workspace-general-agent）
- [2026-03-25] [POLICY] 写入生图默认规则：人物图片默认中国人外貌（source=workspace-general-agent）
- [2026-03-25] [POLICY] 生图默认规则：人物图片默认中国人外貌，已写入 EXTEND.md（source=workspace-general-agent）
- [2026-03-25] [POLICY] 2026-03-25 13:01 GMT+8：用户要求“调用长任务技能”，基于这次通达信改写经验，广泛调研 GitHub 开源项目与现成轮子，目标是提出一个“根据提示词或其他代码/策略描述生成通达信指标”的完整技能方案；用户明确要求先调研、不要重复造轮子，方案同意后再开工。（source=workspace-stock-analyst-agent）
- [2026-03-25] [POLICY] 2026-03-25 13:39 GMT+8：用户明确批准按上轮方案直接开工，要求“调用长任务技能，按照上面调研方案，调用技能创造技能”，直接写出生成通达信公式的技能。（source=workspace-stock-analyst-agent）
- [2026-03-25] [POLICY] 截至 2026-03-25 14:22 GMT+8，已确认当前 MVP 的核心缺口：无论副图 / 选股 / 预警 / Pine 请求，脚本都会回落为 `main_chart`；下一步必须先把 `formula_type` 与渲染层解耦，再继续落副图与选股预警能力。（source=workspace-stock-analyst-agent）
- [2026-03-25] [POLICY] 2026-03-25 21:03-21:04 GMT+8：用户明确要求“结束运行子代理，重新推进”。已核实当前无 active subagent；随后手动终止旧执行链，并在 `tasks/QUEUE.md` 的 Done 区记录“terminated-before-completion”原因，避免旧卡死任务继续占位。（source=workspace-stock-analyst-agent）
- [2026-03-25] [POLICY] 用户要求：将今天新存入 Dinox 的 438 篇文稿，移动至“制定文章阅读”卡片盒，并沿用之前 Dinox 批量工作流与技能。（source=workspace-tech-explorer-agent）
- [2026-03-25] [POLICY] 用户决策：删除共享层技能 `~/.openclaw/skills/save-to-dinox`，因为 `dinoxai-notes` 已覆盖其能力，后续默认只保留后者。（source=workspace-tech-explorer-agent）
- [2026-03-25] [POLICY] 用户明确约束：围绕飞书策略稿 `JqUbdSwNhoZGQzx5naEc6Gban91`，按“16张表”的缠论动态买卖点演化去实现；不叠加资金流等无 L2 功能；必须是**一个单文件策略代码**，可直接复制到 QMT 使用，不允许额外 py 联动。（source=workspace-trend-agent）
- [2026-03-25] [POLICY] 这条纠正会推翻刚完成的 v1.2 方向假设：它可能更像“QMT 内嵌兼容版修补”，但不是用户真正要的最终运行形态。后续必须明确区分两条路线：A) QMT 内嵌脚本；B) MiniQMT 外部 xtquant 脚本。当前主线应切到 B。（source=workspace-trend-agent）
- [2026-03-25] [POLICY] 新约束：1）不允许额外 py 联动；2）以缠论动态买卖点演化为核心，不叠加资金流；3）要深度研究 QMT 接口编写规范，优先保证实盘可运行；4）如果某些功能无法在当前约束下实现，必须明确告知，但不能留半成品占位主路径。（source=workspace-trend-agent）
- [2026-03-25] [POLICY] 用户明确纠正：提供的技能文档对应 **MiniQMT 外部 Python / xtquant SDK**，不是 QMT 编辑器内嵌策略。这条纠正改变了最终交付形态：`qmt_chan_dynamic_singlefile_v1.py / v1.2.py` 不再作为最终版，仅保留为 QMT 内嵌分支参考。（source=workspace-trend-agent）
- [2026-03-25] [POLICY] 已按用户要求触发 **长任务技能** 路径：创建 `tasks/QUEUE.md`，通过 long-task frontdoor 写入 `@trend-agent: MiniQMT 技能解压安装口径对齐 + QMT 单文件策略 v1.2 复核收敛` 队列任务，并启动子任务继续按技能文档重审策略。（source=workspace-trend-agent）

## 2026-03-26 新增
- [2026-03-26] [POLICY] 16:09 用户要求安装 ima 技能，提供下载地址：[link]（source=workspace-cognitive-agent）
- [2026-03-26] [POLICY] 16:16 用户要求将 ima 技能改为全局共享技能，供 多代理统一使用。（source=workspace-cognitive-agent）
- [2026-03-26] [POLICY] 12:54 GMT+8 用户明确要求：后续修改后必须直接给出“可整段复制使用”的全版公式，不要只给局部 diff。（source=workspace-stock-analyst-agent）
- [2026-03-26] [POLICY] 用户明确确认：本轮不是继续 MiniQMT 外部 Python 版，而是要输出 **QMT 编辑器内嵌版**。（source=workspace-trend-agent）
- [2026-03-26] [POLICY] 当前应答口径：先完成设计收束（哪些逻辑必须等价、哪些仅做接口映射），再输出单文件代码与飞书交付版。（source=workspace-trend-agent）
- [2026-03-26] [POLICY] 后续规避口径：新 session 首条消息默认使用更短、更中性的纯问候；一旦连续出现模型层错误，立即改发最小兜底文本并向用户说明“刚才是模型拦截，不是任务没跑”。（source=workspace-trend-agent）
- [2026-03-26] [POLICY] 14:34 用户确认继续，并新增明确要求：形成的文档必须**仔细、具体、给代码新手也能帮助写出来**。后续文档默认采用“概念解释 + 对象定义 + 状态流 + 伪代码 + 实现提示”五层写法。（source=workspace-trend-agent）

## 2026-03-27 新增
- [2026-03-27] [POLICY] 约束：必须有**具体数据**与**政策文件依据**支撑。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 用户明确要求：**继续推进** 当前《中国电力市场改革与六盘水火电输出大市突围路径深度报告》任务。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 用户明确要求：**调用长任务技能推进** 当前电力市场改革深报任务。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 执行含义：默认继续当前长任务，不必再等待确认；优先朝终稿方向连续推进。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 用户要求：**调用深度搜索调研技能 + 长任务技能**，围绕**查理·芒格的多元思维模型**做一篇不少于 **5 万字** 的深度报告。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 新约束：后续必须优先回**细颗粒度里程碑 + 当前已完成到哪一步**，避免仅汇报笼统的“正文扩写中”。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 行为修正：后续长任务必须优先给用户**真实阶段 + 已完成内容 + 下一步**，不能只说“还在进行中”。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 用户明确反馈：**“继续推进，不要老是让我问”**。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 执行要求：后续每完成一个细里程碑、修完一个关键问题、或切换到新章节时，主动对外同步；默认采用“已完成什么 / 正在做什么 / 下一步是什么”三段式汇报。（source=workspace-cognitive-agent）
- [2026-03-27] [POLICY] 10:31 GMT+8 用户纠偏关键定义：**笔必须包含一个独立 3K 中枢；一个 3K 中枢只能被一个笔使用，不能多重复用。** 这意味着前一版“最近 4 个转折点生成 3 笔，再取交集”的 canonical 化简路径不符合当前任务目标；后续改写必须切换为“3K中枢原子化 + 笔与3K中枢一一映射 + 禁止共享”的建模口径。（source=workspace-stock-analyst-agent）
- [2026-03-27] [POLICY] 10:49 GMT+8 用户继续追加核心约束：**本级别中枢只由笔构成**，并要求从量化视角把所有存在迁移/歧义的细节按 MECE 原则固定化，形成一套“缠论走势唯一定义方案”。这意味着后续规范必须明确：同级中枢禁止直接由K线/分型混算，只允许由已确认笔序列生成。（source=workspace-stock-analyst-agent）
- [2026-03-27] [POLICY] 11:17 GMT+8 用户要求：**推动落地一个可直接指导量化代码编写的完整方案，按 MECE 原则细化所有细节；凡是我拿不准的地方，先明确提出问题，经过用户互动后再确定正式方案。** 后续交付策略应切换为：先输出“草案 + 待确认问题清单”，而不是一次性假定所有 tie-break。（source=workspace-stock-analyst-agent）
- [2026-03-27] [POLICY] 12:12 GMT+8 用户再次反馈通达信报错，但贴出的错误句仍是旧版：`唯一笔折线:POLYLINE(BIEVT,Z3MID),COLORWHITE,LINETHICK2`。判断为用户当前粘贴的仍是旧公式，或编辑器中该旧句未被替换。对外回复应明确指出：错误句本身说明还在用旧行；正确写法必须是无前缀的 `POLYLINE(BIEVT,Z3MID),COLORWHITE,LINETHICK2;`，并继续提供一份完整可复制全版公式。（source=workspace-stock-analyst-agent）
- [2026-03-27] [POLICY] 12:54 GMT+8 用户继续纠偏结构画法：1）本级中枢色块严重遮挡 K 线和笔，后续应取消厚实心色块，改成低遮挡表达（优先边框/上下沿/中轴，不再大面积覆盖）；2）笔的起点和终点必须固定为分型的顶/底点，这个定义不能改。后续重写时，笔的几何骨架必须锚定在分型极值，而不是其他中轴/事件代理点。（source=workspace-stock-analyst-agent）
- [2026-03-27] [POLICY] 本轮交付必须默认遵守 2026-03-26 的兼容性经验：避免裸 `NOT X`，避免 `TR` 等保留名冲突，修改后直接回完整可复制公式。（source=workspace-stock-analyst-agent）

## 2026-03-28 新增
- [2026-03-28] [POLICY] 用户要求：从零开始，开发一个运行于 Windows 的 MiniQMT 缠论交易策略，需有可视化买卖点；基于 GitHub 相关开源项目广泛调研 + 深度搜索，形成不少于 5 万字的具体开发方案，并显式调用长任务技能开始执行。（source=workspace-trend-agent）
- [2026-03-28] [POLICY] 用户要求将“这次为什么顺利推进、前面一次为什么没有”的复盘经验，正式写入长任务技能总结。（source=workspace-trend-agent）

## 2026-03-29 新增
- [2026-03-29] [POLICY] 原状态：仅在 /root/.openclaw/skills/ima-skill 和默认 workspace/skills/ 存在，6个代理均缺失（source=workspace-general-agent）

## 2026-03-30 新增
- [2026-03-30] [POLICY] 用户/系统要求：后续产出的认知分析、拓扑研究等长期价值内容，默认自动归档至该卡片盒。（source=workspace-cognitive-agent）
- [2026-03-30] [POLICY] WAF绕过：必须用Chrome UA，python-ima-skill/1.0 等自定义UA会被501拦截（source=workspace-stock-analyst-agent）
- [2026-03-30] [POLICY] WAF要求：User-Agent必须为标准浏览器UA（Chrome/Safari等）（source=workspace-stock-analyst-agent）
- [2026-03-30] [POLICY] 规则：每次新增指标后必须同步更新此索引（source=workspace-stock-analyst-agent）
- [2026-03-30] [POLICY] 用户要求落实：写入后同步索引，按MECE原则自动分类，写入永久记忆（source=workspace-stock-analyst-agent）
- [2026-03-30] [POLICY] 后续约定：热点周报、趋势分析与其他长期有效成果，完成后默认自动归档到该卡片盒。（source=workspace-trend-agent）

## 2026-03-31 新增
- [2026-03-31] [POLICY] 实战上默认先静态、后选择/剪枝、最后才运行时编辑；不要一上来就追求全动态。（source=workspace-general-agent）
- [2026-03-31] [POLICY] 07:19 用户要求继续，进入《OpenClaw 工作流优化改造清单（P0/P1/P2）》阶段。（source=workspace-general-agent）
- [2026-03-31] [POLICY] 07:31 用户要求：由我选择最适合的方向，并同步改造 多代理。（source=workspace-general-agent）
- [2026-03-31] [POLICY] 用户要求：选择最适合当前体系的工作流优化改造方向，并同步落地到 多代理。（source=workspace-general-agent）
- [2026-03-31] [POLICY] 用户要求：将宿主机 Codex 默认模型切到 `gpt-5.4`，并对 OpenClaw 做一遍自检。（source=workspace-general-agent）
- [2026-03-31] [POLICY] **模型选择器**：默认 / fallback / 专用模型（source=workspace-general-agent）
- [2026-03-31] [POLICY] 需特别遵守既有通达信兼容经验：避免裸 `NOT X` 写法、避免 `TR` 等保留名冲突、最终若给公式必须提供整段可复制全版。（source=workspace-stock-analyst-agent）
- [2026-03-31] [POLICY] 09:22 GMT+8 用户要求：对刚生成的 `VAM+HBO脚印压缩版副图` 提供更详细的指标原理说明与使用技巧。（source=workspace-stock-analyst-agent）
- [2026-03-31] [POLICY] 15:51 GMT+8 用户要求：把本轮提炼出的“代码实现亮点/工程手法”正式写入通达信指标编写技能参考；同时把画线实现代码规则也固化进技能，避免后续再因画线/颜色/线型/填充等问题反复报错。（source=workspace-stock-analyst-agent）
- [2026-03-31] [POLICY] 默认按更具体、更高价值的 **B 路径** 执行：先固化“长任务四段回执 + 主代理验收收口机制”。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 先不急着直接实现，按设计优先原则先澄清面板的默认使用场景与成功标准。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 继续确认这个面板默认应该在什么时机主动浮出。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] Context: 我询问面板默认在 A/B/C 哪些时机主动浮出，用户回复“c”。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 默认触发时机定为：**新 session 启动 + 用户明确说继续/推进 + heartbeat/长任务结束后按需浮出**。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 原则：允许主动，但必须轻提醒，不能高频打扰。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 继续确认面板默认显示几栏，避免它膨胀成第二套任务系统。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] Context: 我询问面板默认栏位数 A/B/C，用户回复“b”。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 主动推进面板默认采用 **4 栏**：`正在推进 / 等你确认 / 已阻塞 / 可主动补位`。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 必须保持轻量，不能膨胀成第二套任务系统。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] Context: 用户明确给出新的回复风格与绝对禁令，要求后续严格遵循。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 禁止列表结构，信息必须写进自然段。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] Context: 用户要求保持现有可用模型不变，直接删除配置中的失效模型项，并要求仔细检查，防止同类错误再次出现。（source=workspace-tech-explorer-agent）
- [2026-03-31] [POLICY] 08:38 用户明确要求：从今天起，08:00 / 13:00 / 20:00 每轮巡检结束后，必须主动补发/发送“3行摘要 + 当日文档链接”，不要只静默写飞书日报。（source=workspace-trend-agent）
- [2026-03-31] [POLICY] 已修正规则：若 watchdog 补齐的正是 08:00 / 13:00 / 20:00 任一正式时点，补写成功后也必须向用户补发该时点的 3 行摘要 + 链接，不能继续静默。（source=workspace-trend-agent）
- [2026-03-31] [POLICY] 21:49 用户要求“调用长任务技能推进”。已按 long-task skill 执行完整前门链路：（source=workspace-trend-agent）

## 2026-04-01 新增
- [2026-04-01] [POLICY] 12:43 用户确认自动做梦升级路线选择 **C（折中版）**：本轮先做轻量嫁接版（程序记忆层 + 索引层），但接口设计必须保留未来扩到完整 Auto-Dream（评分/遗忘/仪表盘）的能力。（source=workspace-general-agent）
- [2026-04-01] [POLICY] 用户明确要求写入永久记忆：心跳回复除系统专用词外，一律中文回复。（source=workspace-cognitive-agent）
- [2026-04-01] [POLICY] **决策**: 用户明确要求终止“缠论MACD完善”任务。（source=workspace-stock-analyst-agent）
- [2026-04-01] [POLICY] 用户 08:38 提供新服务商 zhongzhuan（baseUrl: api.zhongzhuan.win/v1），要求注册 claude-opus-4-6 为默认模型。（source=workspace-tech-explorer-agent）
- [2026-04-01] [POLICY] 用户要求检查系统架构 bug。（source=workspace-tech-explorer-agent）
- [2026-04-01] [POLICY] 默认模型：zhongzhuan-liang/claude-opus-4-6（已稳定）（source=workspace-tech-explorer-agent）
- [2026-04-09] [POLICY] OpenClaw“自己停”治理后续必须按六代理共享能力设计：优先落共享层/运行时/公共协议/统一 hook，先做跨代理共享的 `stop_class` 分类、delivery 完成判定、误 yield 治理与收口协议，避免单代理特化补丁。（source=workspace-tech-explorer-agent）
- [2026-04-01] [POLICY] 2026-04-01 03:44 用户再次明确要求：“推进，不要中断”。这意味着该长任务默认继续执行，不等待额外确认；后续应少解释、多把实质正文直接并入主稿，并在阶段切换时再做简短汇报。（source=workspace-trend-agent）
- [2026-04-01] [POLICY] 08:46 用户再次明确指令：`继续任务，不要中途停`。当前语境仍指向《通达信“暗盘资金指标”深度研究》长任务；后续默认不断线推进，不再回到空进度解释，优先直接推进下一里程碑（L2版指标组件 / 非L2代理因子 / 参数映射表）并在阶段切换后再做简短同步。（source=workspace-trend-agent）
- [2026-04-01] [POLICY] 12:32 用户新增跨代理输出规则：多代理都要记住——心跳回复除专有名词外必须使用中文，不要夹带英文表达。这是长期偏好，需同步到共享偏好层。（source=workspace-writer-agent）

## 2026-04-02 新增
- [2026-04-02] [POLICY] 用户要求：文章/问题分析采用“推荐协议 + 精炼协议”组合。（source=workspace-cognitive-agent）
- [2026-04-02] [POLICY] 用户明确偏好：不要止于表面解释，要深度分析后彻底解决。（source=workspace-cognitive-agent）

## 2026-04-04 新增
- [2026-04-04] [POLICY] 用户要求：克隆并安装 `lijigang/ljg-skills`，供 多代理全局共享。（source=workspace-cognitive-agent）

## 2026-04-06 新增
- [2026-04-06] [POLICY] 用户明确指出：当对应人物视角技能已存在且匹配问题时，应优先自动调用，不应只做普通模仿式回答。（source=workspace-cognitive-agent）
- [2026-04-06] [POLICY] 用户明确选择先走“方案 2”：不做整版重写，先做“小型二版试补”。（source=workspace-writer-agent）
- [2026-04-06] [POLICY] B 类：内外混合型，必须双层回答（source=workspace-writer-agent）
- [2026-04-06] [POLICY] C 类：外部证据主导 / 高外部性问题，必须主动降权（source=workspace-writer-agent）
- [2026-04-06] [POLICY] 对缠论、主观图形交易、高自由度交易框架等，不能只答“别迷信”，必须：（source=workspace-writer-agent）

## 2026-04-07 新增
- [2026-04-07] [POLICY] 用户明确要求：按 P0→P4 逐步改进当前工作流，把记忆从补档改成流程节点。（source=workspace-general-agent）
- [2026-04-07] [POLICY] 用户明确要求：继续推进 1) 半自动钩子 2) 模板化写回 3) dream_v2 输出约束。（source=workspace-general-agent）
- [2026-04-07] [POLICY] 用户明确要求：严格审视当前工作流代码，砍掉无效冗余代码，确保稳定高效。（source=workspace-general-agent）
- [2026-04-07] [POLICY] 用户明确选择：推进“备份补强方案”而非停留在说明层。（source=workspace-general-agent）
- [2026-04-07] [POLICY] 后续命中“王阳明视角 / 阳明心学 / 知行合一 / 王阳明会怎么看”等表达时，默认先读取并遵循对应 `SKILL.md`。（source=workspace-cognitive-agent）
- [2026-04-07] [POLICY] 这意味着后续给策略建议时，应优先推荐：低自由度、低解释空间、信号少而硬、风控前置、参数少的系统；不默认推荐高自由度主观框架或过度复杂组合。（source=workspace-cognitive-agent）
- [2026-04-07] [POLICY] 用户要求调用深度搜索/深度研究方式，系统研究 SMC/ICT 聪明钱策略全过程。（source=workspace-stock-analyst-agent）
- [2026-04-07] [POLICY] 若用户继续推进，默认进入**Python 回测项目骨架**阶段，不再停留在概念解释。（source=workspace-stock-analyst-agent）
- [2026-04-07] [POLICY] 形态比例类因子必须做分母保护（source=workspace-stock-analyst-agent）
- [2026-04-07] [POLICY] 当前结论：公文技能已从“通知/汇报/讲话稿”进一步扩展到“理论文章 / 署名文章 / 求是体文章”，并明确要求理论文章必须具备“历史—理论—现实—方法”的完整论证链。（source=workspace-writer-agent）
- [2026-04-07] [POLICY] 结尾必须落到实绩导向与考核体系，而不是停在口号表态（source=workspace-writer-agent）
- [2026-04-07] [POLICY] 每轮必须执行 `package_skill.py` 验证并 git 提交（source=workspace-writer-agent）
- [2026-04-07] [POLICY] 先讲为什么当前必须抓，从服务中心任务、夯实执政根基、推进全面从严治党等层面展开必要性（source=workspace-writer-agent）
- [2026-04-07] [POLICY] 用户明确要求：把习近平总书记两篇重要讲话提升为更上游的公文进化素材，不按普通转载文章处理。（source=workspace-writer-agent）
- [2026-04-07] [POLICY] 用户要求学习重点不是只摘观点，而是重点研究：（source=workspace-writer-agent）

## 2026-04-08 新增
- [2026-04-08] [POLICY] 当前转化方向：优先给主图版本，保留非对称 ATR 通道，并用 `MODE` 切换突破/回归；默认实战建议 `MODE=1` 先做趋势突破。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 用户明确指出：要的不是“为执行力弱而压缩成低分支版本”的优先方案。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 后续默认切换到“全量指标栈 / 研究型框架”视角。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 默认采用分层实现：（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 非对称通道可留作后续增强版，不作为 V1 默认。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 启动信号默认必须同时满足：（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 回踩确认默认必须同时满足：（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] V1 的三买式确认默认走高质量、低误报口径。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 综合评分默认走可排序、可阈值筛选、可接选股/预警的加权评分体系。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 综合评分默认按 100 分制输出，优先服务：（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 0~1 归一化可留作后续研究层映射，不作为 V1 默认展示口径。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 默认目标改为：（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 默认优先保证通达信环境下的稳定性、可用性和可解释性。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 高拟真主图版第一阶段选择：**A. 默认参数原样版**。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 第一版优先贴近 Python 默认参数：（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 第一版严格贴近 Python 默认参数中的 `trading_direction = long`。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 用户明确指出："用完整的指标给我，确保可以复制，下次不要发替换的了"。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 进入通达信公式调试/修正阶段后，若用户要“完整指标”，默认直接给整段可复制终版。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 独立副图版“脉冲质量过滤指标”默认周期：**5 分钟**。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 默认用途偏向：追涨前过滤 / 降低被局部硬拉骗入的概率。（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] `COLORWHITE` 默认主线（source=workspace-stock-analyst-agent）
- [2026-04-08] [POLICY] 当前判断：这篇文章不是煤炭行业资料，不能直接作为“标准引领煤炭行业智能化转型”主稿的事实来源；但它对“中文互联网研究方法”有参考价值，尤其提醒后续调研可补强百度/搜狗微信/头条等中文搜索入口，而不是只依赖默认英文搜索链路。（source=workspace-trend-agent）
- [2026-04-08] [POLICY] 当前执行口径锁定为：继续沿用同一份飞书主稿 `[link] 10 万字完整终稿收束。（source=workspace-trend-agent）
- [2026-04-08] [POLICY] 验收口径：不能只报告“已推进”，必须看到主稿正文显著增长、短板专题补厚，并明确距离终稿还差什么。（source=workspace-trend-agent）
- [2026-04-08] [POLICY] 下一轮执行口径应锁定为：优先补“政策原文引证块 + 国际一手材料块 + 案例表格化块”，目标把主稿从 7 万字继续推向 8.5-9 万字，若可行则继续逼近 10 万字。（source=workspace-trend-agent）
- [2026-04-08] [POLICY] 当前执行口径锁定为：以同一份飞书主稿 `[link] 继续并稿，优先补中国政策逐句化增强、国际监管/认证硬规则专题、经营化收束专题，目标从约 `85424` 字继续推向 `9 万+ / 接近 10 万字` 终稿。（source=workspace-trend-agent）
- [2026-04-08] [POLICY] 用户明确提出新的交付需求：可调用生图技能，根据其发来的文档生成 `1 张主图 + 3 张文中图`，并要求 4 张图片均单独发送。（source=workspace-trend-agent）
- [2026-04-08] [POLICY] 已向用户明确说明：只差生图 provider 选择/初始化这一步；若用户回复“按推荐配置”，默认将以 `Google + 2k + Project` 作为首次配置方案继续执行。（source=workspace-trend-agent）

## 2026-04-09 新增
- [2026-04-09] [POLICY] 后续按用户要求继续收口：保留 `codexapis-claude/claude-opus-4-6` 不删；另新增 OpenAI 风格 provider `codexapis` 来承接 `gpt-5.4`（参考 `sub2api` 口径，使用 `openai-responses` + `Authorization: Bearer` + `OpenAI-Beta: responses=v1`）。（source=workspace-general-agent）
- [2026-04-09] [POLICY] Dinox 写入后必须执行 `dino note detail <note_id>` 回读验收（source=workspace-general-agent）
- [2026-04-09] [POLICY] `extract_items()` 的 generic fallback 仍偏贪心，容易把 heartbeat 过程态、未展开的半截 bullet（如“默认采用分层实现：”）直接升格到 durable/shared。（source=workspace-general-agent）
- [2026-04-09] [POLICY] 写后必须执行 `dino note detail <note_id>` 回读验收。（source=workspace-cognitive-agent）
- [2026-04-09] [POLICY] 在通达信缠论类指标里，**真实分型点** 与 **确认信号点** 必须明确分层：（source=workspace-stock-analyst-agent）
- [2026-04-09] [POLICY] 后续若用户要求“更像主图真实顶底”，默认优先走：（source=workspace-stock-analyst-agent）
- [2026-04-09] [POLICY] 用户明确指出：**单词最大字符数不得超过 15 个，这是铁律**。（source=workspace-stock-analyst-agent）
- [2026-04-09] [POLICY] 后续若要“最大力度”破解“自己停”，不能只盯 `sessions_yield`，必须同时治理：yield 误触发、delivery 尾部、provider/fallback 快失败、heartbeat 噪声、长任务收口链路。（source=workspace-tech-explorer-agent）
- [2026-04-09] [POLICY] 用户明确要求：后续推进不能只修 tech-explorer-agent 本地体验，而要按“六个代理都能享受”的口径设计与落地。（source=workspace-tech-explorer-agent）
- [2026-04-09] [POLICY] 关键变更已吸收：Dinox CLI 统一使用 `--boxes`；正式库只允许长期复用的 canonical card / SOP / 研究结论；`TEST/TMP`、阶段汇报、日报快照、半成品 stub 禁止直接入正式库；写后必须 `dino note detail <note_id>` 回读验收。（source=workspace-trend-agent）
- [2026-04-09] [POLICY] 用户要求删除 `kimi-coding (1)`，并明确要求“要确保不崩溃”。（source=workspace-trend-agent）
- [2026-04-09] [POLICY] [12:56] 本轮沉淀的稳定方法：对“大家谈 / 基层来稿 / 学习教育短评”这类材料，后续优先判断是否属于 `岗位摆入型学习教育短评`，重点看是否具备“岗位切口—总判断—状态校准—职责收束”链条，而不再默认按概念关系短评处理。（source=workspace-writer-agent）
- [2026-04-09] [POLICY] [21:55] 用户明确纠正：对“写作技能进化素材”类公众号文章，必须先拿到正文后再分析；没有正文时，不得只凭标题或题眼做技能吸收判断。后续默认流程改为“先抓全文 → 确认正文完整 → 再做归类与沉淀”。（source=workspace-writer-agent）

## 2026-04-10 新增
- [2026-04-10] [POLICY] **全局默认模型**：`zhongzhuan-liang/claude-sonnet-4-6`（source=workspace-general-agent）
- [2026-04-10] [POLICY] 默认日常模型切换成功（source=workspace-general-agent）
- [2026-04-10] [POLICY] 日常默认模型已切到 **Claude Sonnet 4.6**（source=workspace-general-agent）
- [2026-04-10] [POLICY] **全局默认路由**已经改好了（source=workspace-general-agent）
- [2026-04-10] [POLICY] 但**当前这个主代理**很可能还没完全跟上，存在“默认层已切、新代理层没切”的不一致（source=workspace-general-agent）
- [2026-04-10] [POLICY] ✅ 全局默认 primary：`ccvibe/claude-sonnet-4-5-20250929`（source=workspace-general-agent）
- [2026-04-10] [POLICY] 会话层面 `openclaw models status` 显示主默认为 `xiaoro/gpt-5.3-codex-spark`，global fallback 包含 `ai98/gemini-3-flash-preview`。（source=workspace-tech-explorer-agent）

## 2026-04-12 新增
- [2026-04-12] [DEC] 后续涉及天气、环境、出行、时段体感等场景，默认以“贵州省六盘水市钟山区”为地理上下文；未确认时不擅自套用其他城市。（source=workspace-general-agent）
- [2026-04-12] [DEC] 用户明确拍板：heartbeat 类定时任务的模型不要改，保持/切回 `codexapis/grok-4.20-0309-non-reasoning`；静默投递与单行 `HEARTBEAT_OK` 约束可以保留。（source=workspace-general-agent）
- [2026-04-12] [DEC] 已将 `delivery-mirror` 重复投递问题收口为可维护 hotfix：新增 `scripts/fix_delivery_mirror.py` 与 `docs/delivery-mirror-hotfix.md`，将正常 `routeReply` 路径上的 transcript mirror 关闭，并提供 apply/status/verify/revert 流程。（source=workspace-general-agent）
- [2026-04-12] [POLICY] Candidate: 用户明确要求: 只要提到“王阳明视角”，就要先调用 `wang-yangming-perspective` skill，不接受只做普通模仿式回答。（source=workspace-cognitive-agent）
- [2026-04-12] [POLICY] Candidate: 本轮修正: 已将该要求写入 `MEMORY.md` 持久层。; 已补写 `memory-system/Growth-Log.md`，记录本次纠正与后续动作。; 后续命中“王阳明视角 / 阳明心学 / 知行合一 / 王阳明会怎么看”等表达时，默认先读取并遵循对应 `SKILL.md`。（source=workspace-cognitive-agent）
- [2026-04-12] [POLICY] Candidate: 交易策略适配新增信息: 用户补充了关键自我认知：在量化/交易策略选择上，当前更接近“执行力低于理解力”。; 这意味着后续给策略建议时，应优先推荐：低自由度、低解释空间、信号少而硬、风控前置、参数少的系统；不默认推荐高自由度主观框架或过度复杂组合。（source=workspace-cognitive-agent）
- [2026-04-12] [POLICY] Candidate: 本轮修正: 用户明确指出：当对应人物视角技能已存在且匹配问题时，应优先自动调用，不应只做普通模仿式回答。; 对“用某人物/视角分析”类请求，后续先检查并激活对应 perspective skill，再决定是否补现代专业层。（source=workspace-cognitive-agent）
- [2026-04-12] [POLICY] Candidate: 事件: 用户要求：克隆并安装 `lijigang/ljg-skills`，供 多代理全局共享。（source=workspace-cognitive-agent）
- [2026-04-12] [POLICY] Candidate: 已落地: 位置指标做状态解释层，不单独神化成信号层; `SLOPE`/斜率类信号优先归一化，少用魔法常数; 阈值优先走历史分位数，少用固定 95/5/7; 变量名必须使用业务语义，禁止照抄 `LIJINZ1..14`（source=workspace-stock-analyst-agent）
- [2026-04-12] [POLICY] Candidate: 用户请求: 用户要求调用深度搜索/深度研究方式，系统研究 SMC/ICT 聪明钱策略全过程。; 明确要求重点覆盖：Michael Huddleston / ICT 核心观点、MECE 结构拆解、面向新手讲清楚、可直接改写成量化程序。; 重点落地场景：**中国期货**，并给出 **5分钟 / 30分钟 / 日线** 多维使用方案。; 字数要求：**不少于 3 万字**。（source=workspace-stock-analyst-agent）
- [2026-04-12] [POLICY] Candidate: 用 DP + VQ 把连续、噪声大的历史最优轨迹压缩成可复用的离散策略原型库; 用 horizon-level 选择器处理慢变量（当前更像哪种市场局面）; 用 step-level adapter 处理快变量（突发异动、止损、机会窗口）; 用 regret-aware reward 约束“唯一一次干预”必须打在高价值时刻，而不是浪费在小波动上（source=workspace-stock-analyst-agent）
- [2026-04-12] [POLICY] Candidate: 第二版增强清单已落稿: 事业观补证据清单; 用户明确选择先走“方案 2”：不做整版重写，先做“小型二版试补”。（source=workspace-writer-agent）
- [2026-04-12] [POLICY] Candidate: 已完成的小型二版试补（直接改本体）: A 类：内在工夫主导，可由王阳明主答; B 类：内外混合型，必须双层回答; C 类：外部证据主导 / 高外部性问题，必须主动降权; 加入高风险触发词：量化、回测、因子、算法、法律、医疗、A/B test、制度设计、KPI 等（source=workspace-writer-agent）

## 2026-04-13 新增
- [2026-04-13] [POLICY] Candidate: Assistant: 石头哥，我是汤子，人在，状态也在线；顺带说一句，我这轮运行模型是 `codexapis/gpt-5.4`，默认模型是 `codexapis/openai/gpt-5.4`。 今天你想先推进哪件事？（source=workspace-general-agent）
- [2026-04-13] [POLICY] OpenClaw 不是"不会进化"，而是"默认不会自动长成你想要的样子，需要额外设计进化链路"（source=workspace-general-agent）
- [2026-04-13] [POLICY] - Candidate: 当前判断: Dinox 更接近 Karpathy 的“知识编译层”思想。; 飞书更适合“阅读协作与交付层”。; 真正更稳的工程方案是：本地 raw + Dinox 编译层 + 飞书交付层。 - confidence: 0.00 - evidence: memory/2026-04-06.md:27-29 - recalls: 0 - status: staged - Candidate: 本轮修正: 用户明确指出：当对应人物视角技能已存在且匹配问题时，应优先自动调用，不应只做普通模仿式回答。; 对“用某人物/视角分析”类请求，后续先检查并激活对应 perspective skill，再决定是否补现代专业层。 - confidence: 0.00 - evidence: memory/2026-04-06.md:32-33 - recalls: 0 - status: staged - Candidate: tags: [memory, P0, skills, install, global-share, lifecycle:P1] lifecycle: P1 summary: 2026-04-04 安装 lijigang/ljg-skills 到全局共享目录，6 代理可共用。 - confidence: 0.00 - evidence: memory/2026-04-04.md:2-4 - recalls: 0 - status: staged - Candidate: 事件: 用户要求：克隆并安装 `l [confidence=0.46 evidence=memory/2026-04-12.md:81-100]（source=workspace-cognitive-agent）
- [2026-04-13] [POLICY] Candidate: 10:43 Dinox 共享库规则更新（来自用户同步）: 写后必须执行 `dino note detail <note_id>` 回读验收。; 共享任务状态已写回 `/root/.openclaw/shared-memory/task-graph.json`。（source=workspace-cognitive-agent）
- [2026-04-13] [POLICY] 结论：不是 `payload.model` 未生效。真实 transcript 显示 session 开头先命中 `aihubmix/mimo-v2-flash-free`，随后首个 assistant 请求即报 `404 404 page not found`，然后系统自动 fallback 到 agent 默认模型链，最终落到 `codexapis/gpt-5.4`。（source=workspace-cognitive-agent）
- [2026-04-13] [POLICY] 用户要求补充权限（待用户处理）（source=workspace-stock-analyst-agent）
- [2026-04-13] [POLICY] 飞书默认落盘目录：`DJ9WfQRWulkwIxdeUqqcKDvunDb`（source=workspace-stock-analyst-agent）
- [2026-04-13] [POLICY] Candidate: 15:50 - DECISION - OpenClaw“自己停”问题需要分成设计停机与伪停机两类处理: provider 配额耗尽、fallback 链失效或请求超时，表面像等待继续；; heartbeat / system 回执噪声导致 context 爆炸，收口阶段看起来像卡住；; 子代理 completion event / pending requests / 长文串行写入导致最后一公里卡住。; 后续若要“最大力度”破解“自己停”，不能只盯 `sessions_yield`，必须同时治理：yield 误触发、delivery 尾部、provide（source=workspace-tech-explorer-agent）
- [2026-04-13] [POLICY] Candidate: 20:15 - POLICY - “自己停”治理必须按六代理共享能力设计: 用户明确要求：后续推进不能只修 tech-explorer-agent 本地体验，而要按“六个代理都能享受”的口径设计与落地。; 当前执行约束：优先选择共享层/运行时/公共协议/统一 hook 的改法，避免做单代理特化补丁。; 当前收敛实现方向：先做跨代理共享的 `stop_class` 分类、delivery 完成判定、误 yield 治理与收口协议，再决定是否给个别代理做附加优化。（source=workspace-tech-explorer-agent）
- [2026-04-13] [POLICY] 用户明确要求：不要只是建一个 `web-routing` skill，要把它真正接入后续执行习惯；也就是今后遇到 URL / 搜索 / 网页阅读 / 多站点调研任务时，默认先按该 skill 选路，并把新站点稳定路径持续回写为 pattern。（source=workspace-trend-agent）
- [2026-04-13] [POLICY] 当前执行基线：专项 skill / 专用提取器 → `web_fetch` → `web_search`/`tavily_search`（找入口）→ `browser` → 子代理并行；浏览器不再作为默认入口。（source=workspace-trend-agent）
- [2026-04-13] [POLICY] 已同步把“世界知识默认归档”写入 `AGENTS.md`：后续遇到外部世界中的稳定知识、跨代理复用事实、跨任务持续追踪证据链时，优先进入 world-brain；用户偏好、agent 规则、当前会话断点仍留在 agent memory / session 层。（source=workspace-trend-agent）
- [2026-04-13] [POLICY] 把"世界知识默认归档到 world-brain"写入 AGENTS.md（source=workspace-trend-agent）
- [2026-04-13] [POLICY] Candidate: [12:56] 本轮沉淀的稳定方法：对“大家谈 / 基层来稿 / 学习教育短评”这类材料，后续优先判断是否属于 `岗位摆入型学习教育短评`，重点看是否具备“岗位切口—总判断—状态校准—职责收束”链条，而不再默认按概念关系短评处理。; [12:57] 本地提交：`0bc9907` `Absorb self-placement commentary into official skill`。; [13:35] 用户发送微信公众号文章 `[link]（source=workspace-writer-agent）

## 2026-04-14 新增
- [2026-04-14] [POLICY] Candidate: 2026-04-07 记忆驱动工作流改造: 用户明确要求：按 P0→P4 逐步改进当前工作流，把记忆从补档改成流程节点。; 本轮已完成：P0 checkpoint、P1 recall、P2 writeback、P3 dream consolidation、P4 全链路总纲落盘。（source=workspace-general-agent）
- [2026-04-14] [POLICY] Candidate: **20:14** - FACT - 当前会话与主代理模型状态核对: 会话层面 `openclaw models status` 显示主默认为 `xiaoro/gpt-5.3-codex-spark`，global fallback 包含 `ai98/gemini-3-flash-preview`。; 当前 tech-explorer-agent 配置主模型仍为 `zhongzhuan-liang/claude-opus-4-6`，备用 `xiaoro/gpt-5.4`（未改写）。; 当时该会话实际活动模型历史里出现 `gemini-3-flash-previe →src:2026-04-10:17（source=workspace-tech-explorer-agent）
- [2026-04-14] [POLICY] Candidate: Assistant: 我再把 `AGENTS.md` 里加一条默认纪律：涉及“世界知识”时，先查/写 `world-brain`，不再混进 agent memory。然后提交这轮改动。（source=workspace-trend-agent）
- 2026-04-16：确立 Governor × brain 双脑协同执行基线：brain 主外，Governor 主内；两者轻连接、强协同，不追求过度互写。
- 2026-04-16：trend-agent 今日故障确认为模型链故障而非代理断线；连续 401/invalid token 优先按模型层排障，并对 fallback 适配性做单独判断。

## 2026-04-15 新增
- [2026-04-15] [POLICY] Candidate: Possible Lasting Truths: 任务执行必须配置 force-status-refresh 标志，确保状态更新与里程碑节点解耦。\n四、经验写回与记忆进化（来源于静默任务）\n- **SEM 任务（每日高价值经验写回）**：执行状态 ok。结论指出长任务技能链已进入稳定实战阶段，未来任务不再讨论“怎么做”，默认按 queue-first + subagent 自动发车执行。\n- **长任务工程化总结**：执行状态 ok。明确了后续工作将专注于“任务真理源”和“技能热刷新”的建设。\n五、技能固化提议\n1. **技能名**：Task-（source=workspace-general-agent）
- [2026-04-15] [POLICY] Candidate: DEC: 确立网关生存第一原则：网关是生命线，任何可能影响网关的操作必须经过完整验证流程; 部署临时 watchdog 守护进程（PID 2026281），每 60 秒检查网关健康并自动恢复（source=workspace-general-agent）
- [2026-04-15] [POLICY] Candidate: User: [Wed 2026-04-15 06:02 GMT+8] Write a dream diary entry from these memory fragments: - 任务执行必须配置 force-status-refresh 标志，确保状态更新与里程碑节点解耦。\n四、经验写回与记忆进化（来源于静默任务）\n- **SEM 任务（每日高价值经验写回）**：执行状态 ok。结论指出长任务技能链已进入稳定实战阶段，未来任务不再讨论“怎么做”，默认按 queue-first + subagent 自动发车执行。\n- **长任务工程化总结**（source=workspace-general-agent）
- [2026-04-15] [POLICY] Candidate: Assistant: 已写入 Dinox 六代理共享知识库，两条笔记均已验收： | 笔记 | ID | 状态 | |------|-----|------| | 非L2版·隐蔽吸筹代理分 | `019d8e02-45b4-7df2-b355-8cebeac04fd0` | ✅ 已写入 | | L2版·暗盘净吸纳分 | `019d8e02-86dd-7503-a430-4df7df188841` | ✅ 已写入 | 完整公式源码在本地报告中，笔记里是摘要+核心逻辑+使用说明。**后续生成指标文档默认同步写入 Dinox**，MEMORY.md 已更新决策台（source=workspace-stock-analyst-agent）
- [2026-04-15] [POLICY] Candidate: User: [Wed 2026-04-15 06:04 GMT+8] [Subagent Context] You are running as a subagent (depth 1/1). Results auto-announce to your requester; do not busy-poll for status. [Subagent Task]: 你是趋势巡检子代理，负责执行 2026-04-15 08:00 全量巡检（北京时间）。 ## 当前状态（必须严格遵守） - heartbeat-state.json 已写入：lastNotif（source=workspace-trend-agent）
- [2026-04-15] [POLICY] [20:14] 用户再次明确公文写作偏好：正文必须按正常文章规范补齐逗号等标点；限制的是标题不用双引号和逗号类标题标点，不能把标题规则错误扩大到正文；并要求写入永久记忆。（source=workspace-writer-agent）

## 2026-04-16 新增
- [2026-04-16] [POLICY] Candidate: Assistant: 🦊 [Auto-Dream] 待审批技能草案（2天未处理） **draft_20260413212614_Dinox 共享库规范升级 CLI 统一** --- **核心规则** - Dinox CLI 统一用 `--boxes`（不再是 `--box` 或 `--zettel_boxes`） - 正式库禁收 TEST/TMP、阶段汇报、stub - 写后必须 `dino note detail <note_id>` 回读验收 **失效条件** - 相关工作流已废弃或被新规范替代 --- ⚠️ 请审阅： approve → 晋升技能（source=workspace-cognitive-agent）
- [2026-04-16] [POLICY] Candidate: 关键经验（需长期记住）: 在通达信缠论类指标里，**真实分型点** 与 **确认信号点** 必须明确分层：; 真实分型点 = 视觉锚点 / 结构层；; 确认信号点 = 右侧确认后的交易锚点 / 执行层。; 不能再把 `确认点` 直接标成主图上的 `真实顶底`，否则一定会被用户指出“和真实分型不匹配”。（source=workspace-stock-analyst-agent）
- [2026-04-16] [POLICY] 2026-04-16 | POLICY | 用户明确选择“双脑协同，不用过度互传”的架构方向：brain 主外（外部知识/长期认知/知识 wiki），Governor 主内（系统使用/资源分配/技能调取/长任务推进/执行反省/技能进化）；两者轻连接、强协同，不追求全自动互相改写。（source=workspace-tech-explorer-agent）
- [2026-04-16] [POLICY] 2026-04-16 | POLICY | 用户明确要求把 Superpowers 借鉴出的工程纪律继续扩散到整套长任务系统，而不只停留在 Governor 内核；重点字段包括 `plan_required / verification_required / acceptance_level` 与 `planned / verified / delivered`。（source=workspace-tech-explorer-agent）
- [2026-04-16] [POLICY] Candidate: 11:45 联网任务默认路由正式生效: 在 `AGENTS.md` 新增“联网任务默认路由（2026-04-13 起生效）”，把 URL / 搜索 / 动态页面 / 登录态页面 / 多目标调研的默认分流写成执行纪律；; 在 `memory-system/Evolution-Rules.md` 新增两条行为规则：`R-2026-04-13-01`（联网任务默认先走 web-routing，再按结果升级）与 `R-2026-04-13-02`（新站点稳定路径必须回写 site-patterns）；; 在 `MEMORY.md` 新增 Durable Upda（source=workspace-trend-agent）
- [2026-04-16] [POLICY] Candidate: 13:39 World Brain 结构层已正式落地: `schema.md`：定义统一页面骨架（Compiled Truth + Timeline 双层结构）; 各子目录 `README.md`; 已同步把“世界知识默认归档”写入 `AGENTS.md`：后续遇到外部世界中的稳定知识、跨代理复用事实、跨任务持续追踪证据链时，优先进入 world-brain；用户偏好、agent 规则、当前会话断点仍留在 agent memory / session 层。（source=workspace-trend-agent）
- [2026-04-16] [POLICY] Candidate: 第三轮：GBrain + MemOS + Memos 三方深度对比与 world-brain 落地: 把"世界知识默认归档到 world-brain"写入 AGENTS.md; 已创建首批三个内容页：; `articles/20260413-gbrain-memos-memos-comparison.md`（已回读确认格式正确）; `concepts/compiled-truth-and-timeline.md`（source=workspace-trend-agent）
- [2026-04-16] [POLICY] [ ] 原始文档（Folhd3flXoDHHFxmTKlcEYPhn6e）尚未更新，用户要求的是原文档重排（source=workspace-trend-agent）
- [2026-04-16] [POLICY] 用户明确决策：继续执行 3 件事，且要真正落地到自动链路：①把《高中生学习心理辅导课程主题体系研究报告》从 `tasks/QUEUE.md` 的 `Ready` 正式切到 `In Progress`；②让 `launcher / progress / closeout` 三类状态文件都改指向这份报告任务；③从该任务恢复自动里程碑播报与最终自动收口。（source=workspace-trend-agent）

## 2026-04-19 新增
- [2026-04-19] [POLICY] Candidate: L0 (19): Candidate: **2026-04-15 reflection** - REFLECTION - Theme: assistant; Candidate: **2026-04-15 reflection** - REFLECTION - Theme: user; Candidate: **2026-04-15 reflection** - REFLECTION - Theme: heartbeat-ok; Candidate: **20:12** - FACT - 用户要求切主代理模型到 ccvibe: 用户提供主模型配置目标：`（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Candidate: L0 (20): Candidate: **2026-04-14 reflection** - REFLECTION - Theme: user; Candidate: **2026-04-14 reflection** - REFLECTION - Theme: heartbeat-ok; Candidate: **2026-04-14 reflection** - REFLECTION - Theme: assistant; Candidate: **20:12** - FACT - 用户要求切主代理模型到 ccvibe: 用户提供主模型配置目标：`（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 后续涉及安装/部署/迁移任务时，默认目标必须是**完整安装**，不得因资源、耗时、依赖多而自行降级为轻量版、裁剪版、临时版。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 若完整安装存在阻碍，应先报告阻碍并请求用户决策，而不是自行切换为“先跑起来”的简化方案。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 只有在用户明确同意的情况下，才允许降级安装或改走轻量路径。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 后续在“只装一个项目统一管理模型”的语境下，默认把 LiteLLM 作为优先推荐，而不是 OpenClawSwitch。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Context: 用户提供 AICY 接口地址与模型信息，并明确要求“调用 governor 新增服务商”，同时强调网关重启路径与默认不一致，模型列表要关注多处注册到位。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 新增 provider / model、修改模型列表、切换脚本预设、网关敏感配置时，默认走 Governor 的 `ops_change` 路径，不走临场散改。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 网关重载/重启视为环境相关操作，优先按技能与运行态证据执行，不默认盲重启。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 这是用户明确设定的变更纪律，会反复影响模型治理与运行态操作。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Context: 写作代理切到 `aicypro/gpt-5.4-mini` 后不通，用户明确反馈“通过其他渠道测试模型没有问题，仔细查看是什么配置错误”。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Context: 用户要求检查 多代理健康并在认知代理断开时自动重连。排查中发现，早前为了调 Hermes Feishu 复用了认知代理渠道参数，导致 OpenClaw 侧认知代理 Feishu 配对被摘掉后需要恢复。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Context: 用户明确要求“检查目前全局模型和6个代理模型设置，6个代理分别建自己的模型设置，覆盖全局的”。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 全局默认模型只作为兜底，不作为六代理主模型来源。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 模型配置改动后必须额外检查活跃 session 是否仍沿用旧模型链；仅改配置文件不等于当前会话立即切过去。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Context: 用户明确指令“把投资代理的模型默认为aicypro/gpt-5.4-mini”。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] `stock-analyst-agent` 的默认 primary 目标应指向 `aicypro/gpt-5.4-mini`。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] Context: 用户要求复盘近 2 天 Governor 日志，判断是否达到预期并提出进化方向。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] 这是用户要求的系统级评估结论，后续 Governor 2.0 路线图应以此为基准。（source=workspace-tech-explorer-agent）
- [2026-04-19] [POLICY] **任务执行层 ≠ 用户感知层** 前面那次就是这个错觉没有被及时打掉。 #### 3）前面那次缺少“显式启动 + 显式进度 + 显式收口” 前面更像这样： “收到任务” → “内部继续做一些局部动作” → “用户没收到稳定进度” → “用户判断：长任务没反应” 而这次是： “收到任务” → “立刻建主稿并回链” → “显式启动 subagent” → “里程碑播报” → “自动 Done 收口” 这就是差别。 --- ### 一句话归因 如果把原因压成一句： **前面失败在“长任务入口被调用了，但长任务流程没有被用户感知到”；这次成功在“把入口、执行、播报、收口全部显式化了”。** --- ### 失效触发条件 这套顺利推进模式，碰到下面几种情况仍然会失效： 1. **只写队列，不显式启动执行** 2. **启动了执行，但没先给用户可见文档链接** 3. **中间没有里程碑播报** 4. **结束后没有自动 closeout** 5. **新会话首条回复再被模型拦截，且没有最小兜底回复** 只要其中任何一条断掉，用户体感就会重新变成： **“它到底开始了没有？”** --- ### 我现在的固定结论 以后凡是你说“调用长任务技能”，我默认应该按这个顺序走： [confidence=0.56 evidence=memory/2026-03-29.md:175-222]（source=workspace-trend-agent）

## 2026-04-27 新增
- [2026-04-27] [POLICY] 任务: 将此模型设为 general-agent 的默认模型（source=workspace-general-agent）

## 2026-05-01 新增
- [2026-05-01] [DEC] 创建技能进化引擎 `skill_evolution_engine.py`，实现失败驱动学习（source=workspace-general-agent）
- [2026-05-01] [DEC] 将"微信文章必须用 wechat-reader"规则写入技能反模式章节（source=workspace-general-agent）
- [2026-05-01] [DEC] 修复频率判断逻辑（正则提取实际数值）（source=workspace-general-agent）
- [2026-05-01] [DEC] 建立批量文件操作防护规则（R-2026-05-01-10）（source=workspace-general-agent）
- [2026-05-01] [DEC] 写入 Evolution-Rules.md 和 AGENTS.md（source=workspace-general-agent）
- [2026-05-01] [DEC] 明确分批处理、限流、上下文监控、spawn子代理四大原则（source=workspace-general-agent）
- [2026-05-01] [DEC] 永久记住：不在对话中发送无法打开的 .md 文档（source=workspace-general-agent）
- [2026-05-01] [DEC] 需要用户阅读的内容，必须创建飞书文档并发送链接（source=workspace-general-agent）
- [2026-05-01] [DEC] 将"技能变动必须同步图谱"规则写入所有六个代理的 AGENTS.md（source=workspace-general-agent）
- [2026-05-01] [DEC] 规则位置：每个代理的 AGENTS.md 开头（第一个 ## 之前）（source=workspace-general-agent）
- [2026-05-01] [DEC] 基于 skillgraph 调研结果，一次性落地 4 个改进点（source=workspace-general-agent）
- [2026-05-01] [DEC] 借鉴 skillgraph-backend 的 Capability Index + Skill Router + Interactive Skills + 分层记忆（source=workspace-general-agent）
- [2026-05-01] [DEC] 从微信文章吸收 Skill Search 机制（来自 MoliBot Agent 改造经验）（source=workspace-general-agent）
- [2026-05-01] [DEC] 核心：把 Skill 从"隐式提示词能力"变成"运行时显式能力"（source=workspace-general-agent）
- [2026-05-01] [DEC] 基于 MoliBot SkillSearch.ts 源码，实现本系统版本（source=workspace-general-agent）
- [2026-05-01] [DEC] 修复中文分词 + 技能重复两大问题（source=workspace-general-agent）
- [2026-05-01] [DEC] 在所有六代理 AGENTS.md 加入 Skill Policy 块（source=workspace-general-agent）
- [2026-05-01] [DEC] 核心：执行非纯文本任务前，先查询有没有现成 Skill（source=workspace-general-agent）
