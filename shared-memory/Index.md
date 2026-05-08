# Global Index Memory (Shared)
_Durable "Where-is" mappings shared across all agents._

## I-ENTITIES (People/Places/Apps)
- **石头哥**: `ou_272fe1aafc03cddaefb8a3706c67bd71` (Feishu, 日历/任务用)
- **石头哥 (tech-explorer DM)**: `ou_cca29bce92027e992a30cc8ba1ac406f` (Feishu, IM 消息用)
- **个人日程看板**: `QamdbgHdzahV3qs0DHocYIWEnzc` (Bitable app_token)
- **看板数据表**: `tblDkZqRGTNXSl82` (Bitable table_id)
- **飞书知识库**: `7490459105528561667` (Space ID)

## I-MODELS (Model Providers)
- **zhongzhuan-liang**: `https://api.zhongzhuan.win/v1` | 有效: claude-opus-4-6, claude-sonnet-4-6
- **zhongzhuan-liang 无效（已清理）**: claude-haiku-4-5-20251001, claude-sonnet-4.5 — 供应商侧无通道
- **sixmq/anthropic** — 2026-04-01 出现 403 Forbidden，已弃用为主模型

## I-FILES (Key Knowledge)
- **卡片宪法**: `https://www.feishu.cn/docx/HkMDdPzbVoQg5exhMtEcj2ANnag`
- **进阶手册**: `https://www.feishu.cn/docx/YQE6dzCZSogrxexIQq9cvY0nn8e`

## I-ARTICLE-CARD-BITABLE (Shared Workflow IDs)
- **文章卡片知识库 v2（App）**: `MUo2b8dUraIN41szXhQcMPtznFd`
- **信息主表**: `tblc4fwXuEssRPnQ`
- **知识晶体库（单表回退）**: `tblTMDBubZT55uiq`
- **证据表**: `tbl0pGbmdpQL7XaP`
- **案例表**: `tbl68TviMf8pBPUL`
- **逻辑表**: `tblLJgAZOcOgX5aG`
- **行动表**: `tbldsLsXu7pdpMCS`
- **边界表**: `tbl1cNi29Ga8gTW8`

## I-TREND-HOT-PATROL (Shared Workflow IDs)
- **任务 ID**: `trend-agent-hot-patrol`
- **主巡检文档**: `https://www.feishu.cn/docx/LwoNdZg3toHZXWxTHixcmllZn7g`
- **全球热点趋势巡检（App）**: `AdKKbRHTCa1g2fsQQEjcLO3Nnah`
- **全球热点追踪（Table）**: `tblS6WFSmGNKuiX9`
- **状态文件**: `/root/.openclaw/workspace-trend-agent/memory/heartbeat-state.json`

## I-CRON-CONSOLIDATED (Unified Cron Entries)
- **all-agents-daily-self-knowledge**: general-agent 统一执行，08:00 CST，脚本 `self_knowledge_report_all.py`，遍历 6 个 workspace
- **已砍空转心跳**: writer-agent / cognitive-agent / tech-explorer-agent 的 heartbeat-hourly（无实际逻辑）
- **已砍重复自知**: writer / cognitive / tech-explorer / trend 的 daily-self-knowledge（合并到 general）

## I-AUTO-DREAM-V2 (Shared Workflow Files)
- **共享程序记忆落点**: `/root/.openclaw/shared-memory/Procedural.md`
- **共享索引记忆落点**: `/root/.openclaw/shared-memory/Index.md`
- **执行留痕模式**: `<workspace>/memory/dream-log.md`
- **当前认知代理留痕文件**: `/root/.openclaw/workspace-cognitive-agent/memory/dream-log.md`

## I-TDX-COMPATIBILITY (Shared Task Artifacts)
- **Dinox 共享知识笔记**: `SA-20260402-净虹吸近似副图`
- **Dinox note_id**: `019d4c0b-e29b-7664-9365-8526d48a163d`
- **极简副图探针**: `A:C; B:MA(C,5);`

## I-TREND-HOT-PATROL-2026-04-03 (Shared Daily Entry)
- **当日巡检日报**: `https://www.feishu.cn/wiki/Op7ewV1y6iIAA1ki6unc6NOZn6c`
- **固定槽位**: `08:00 全量 / 13:00 增量 / 20:00 增量`
- **13:00 缺口修复结果**: 已在同一日报补齐 `13:00 增量巡检（北京时间 2026-04-03）`

## I-TREND-HOT-PATROL-2026-04-04 (Shared Daily Entry)
- **沿用巡检日报**: `https://www.feishu.cn/wiki/Op7ewV1y6iIAA1ki6unc6NOZn6c`
- **上一日补记报告**: `reports/2026-04-03-2000-heartbeat.md`
- **20:00 缺口修复结果**: 已在同一日报补齐 `20:00 增量巡检（北京时间 2026-04-03）`
- **今日状态复位**: `memory/heartbeat-state.json` 已切到 `date=2026-04-04 / runs=0 / mode=full`
- **任务图下一步**: `trend-agent-hot-patrol -> 等待 2026-04-04 08:00 全量巡检`

## I-2026-04-04-01 Auto-Dream Secondary Evidence Paths
- **任务推进留痕模板**: `<workspace>/memory/task-progression.log`
- **梦境执行留痕模板**: `<workspace>/memory/dream-log.md`
- **最近 daily source 模式**: `<workspace>/memory/YYYY-MM-DD.md`（优先今日，其次昨日）

## I-2026-04-04-02 Skill Graph Warning-Only Audit Artifacts
- **当日审计报告**: `/root/.openclaw/skills/skill-graph-auditor/reports/audit-2026-04-04_030019.json`
- **整改看板**: `/root/.openclaw/workspace-general-agent/tasks/skill-graph-remediation-board.md`
- **工单库**: `/root/.openclaw/workspace-general-agent/tasks/skill-graph-remediation-tickets.json`
- **同步结果**: `warning=10 / critical=0 / 新增 1 / 更新 9 / 重开 0 / 自动关闭 0`
- **新增问题样本**: `dinox-adapter`

## I-2026-04-04-03 Auto-Dream Completion Proof
- **Kickoff evidence path**: `<workspace>/memory/task-progression.log`
- **Completion proof path**: `<workspace>/memory/dream-log.md`
- **Fallback evidence tier**: 今日 daily log 不存在时，使用 `task-progression.log`；但完成态仍只认 `dream-log.md`
- **Shared write targets**: `/root/.openclaw/shared-memory/Procedural.md`；`/root/.openclaw/shared-memory/Index.md`

## I-2026-04-04-04 TDX Article Approximation Artifacts
- **Source daily log**: `/root/.openclaw/workspace-stock-analyst-agent/memory/2026-04-04.md`
- **Article title**: `主力波动率因子，原来截面标准化还能这么用！`
- **Local report**: `/root/.openclaw/workspace-stock-analyst-agent/reports/2026-04-04-主力波动率近似副图.md`
- **Shared knowledge key**: `SA-20260404-主力波动率近似副图`
- **Shared note_id**: `019d55c9-0bc1-70a4-a3fa-c8d228f445ae`

## I-2026-04-05-02 Auto-Dream Midnight Source Caveat
- **Script path template**: `<workspace>/scripts/dream_v2.py`
- **Daily source resolution**: `<workspace>/memory/YYYY-MM-DD.md`（优先今日，其次昨日）
- **Stdout caveat**: `Dreaming on <runtime-date> logs...` 表示运行日，不保证等于实际 source log 日期
- **Completion proof path**: `<workspace>/memory/dream-log.md`

## I-2026-04-05-01 Auto-Dream Closeout Artifacts
- **任务图文件**: `/root/.openclaw/shared-memory/task-graph.json`
- **共享写回目标**: `/root/.openclaw/shared-memory/{Procedural.md,Index.md}`
- **本地写回模板**: `<workspace>/memory-system/{Procedural.md,Index.md}`
- **完成证明模板**: `<workspace>/memory/dream-log.md`

## I-2026-04-05-03 Global Shared Skill Install Artifacts
- **源事件日期**: `2026-04-04`
- **共享仓库目录**: `/root/.openclaw/vendor/ljg-skills`
- **共享技能入口**: `/root/.openclaw/skills/ljg-*`
- **已暴露数量**: `16`
- **关键依赖补齐对象**: `ljg-card`
- **获取回退方式**: `GitHub codeload tarball`
- **目标结果**: `6 个代理可共用同一份 ljg-skills 安装`

## I-2026-04-07-01 Skill Graph Critical Audit Artifacts
- **Latest Audit Report**: `/root/.openclaw/skills/skill-graph-auditor/reports/audit-2026-04-07_030756.json`
- **Remediation Board**: `/root/.openclaw/workspace-general-agent/tasks/skill-graph-remediation-board.md`
- **Ticket Store**: `/root/.openclaw/workspace-general-agent/tasks/skill-graph-remediation-tickets.json`
- **Sync Log**: `/root/.openclaw/workspace-general-agent/logs/skill-graph-remediation.log`
- **Sync History**: `/root/.openclaw/workspace-general-agent/logs/skill-graph-remediation-history.jsonl`
- **Daily Summary Note**: `/root/.openclaw/workspace-general-agent/memory/2026-04-07.md`
- **Sync Counts**: `created 2 / updated 18 / reopened 0 / auto_resolved 0 / offenders 20 / critical_open 2`
- **Critical Offenders**: `nuwa-skill`, `wang-yangming-perspective`


## I-2026-04-08-01 Writing-Superpowers Launch Archive
- **Dinox archive key**: `WR-20260407-writing-superpowers-launch`
- **Dinox note_id**: `019d680b-43d1-7813-98dd-5b1ff4de5985`

## I-2026-04-08-01 Memory MECE Rollup Anchors
- **Rollup Report**: `/root/.openclaw/shared-memory/memory-mece-rollup-2026-04-08.md`
- **Workspace Audit Root**: `/root/.openclaw/workspace-*/reports/memory-mece/`
- **Local Abstract Pattern**: `/root/.openclaw/workspace-*/memory/.abstract`
- **Local Shared Pointer Pattern**: `/root/.openclaw/workspace-*/memory/shared-memory-pointer.md`

## I-2026-04-09-01 Cognitive Memory MECE Archive
- **Source report**: `/root/.openclaw/workspace-cognitive-agent/reports/memory-mece/memory-mece-audit-2026-04-08.md`
- **Dinox note_id**: `019d6e2a-49ca-7590-ad30-de9ea7b8d143`
- **Archive time**: `2026-04-09 01:31 CST`
- **Evidence anchors**: `/root/.openclaw/workspace-cognitive-agent/memory/task-progression.log`；`/root/.openclaw/shared-memory/task-graph.json`
- `governor-brain-dual-governance.md` — Governor × brain 双脑协同工作约定（共享执行基线）

## I-2026-04-18-01 RTK Governor Runtime Pilot Artifacts
- **安装总结主文档**: `https://www.feishu.cn/docx/D6rodpRs4o0Uy3xdyafcDSwTnVd`
- **Level A 自主执行结果**: `https://www.feishu.cn/docx/Xj6BdwFNtoRWbTxTCFZcndrLn5c`
- **四维评估**: `https://www.feishu.cn/docx/CnwUdsgMGoGdt7xQ1owcQCIXnDq`
- **成熟度路线图**: `https://www.feishu.cn/docx/IqbRdirifoqOplxdgjJc0sXmn7c`
- **Gateway 管理与 token 检验复盘**: `https://www.feishu.cn/docx/DEyqdPfUToZqxZxQGgZcd3rbnoe`
- **安装版 runtime 入口**: `/usr/lib/node_modules/openclaw/dist/reply-Dc-Y3T7i.js`
- **正式承载优先层**: `pi-agent-core hooks` (`transformContext / beforeToolCall / afterToolCall`)
- **技能入口**: `/root/.openclaw/workspace-tech-explorer-agent/skills/gateway-management/`

