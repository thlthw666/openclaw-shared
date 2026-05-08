# Central Memory Index - 六代理记忆索引

> 本文件提供六代理各自特有记忆的入口。
> 共享核心在 `core-shared.md`。

---

## 各代理特有记忆入口

| 代理 | MEMORY.md | 特有决策 |
|------|-----------|----------|
| general-agent | `/root/.openclaw/workspace-general-agent/MEMORY.md` | Cron任务、飞书配置 |
| trend-agent | `/root/.openclaw/workspace-trend-agent/MEMORY.md` | 热点推送规则 |
| stock-analyst-agent | `/root/.openclaw/workspace-stock-analyst-agent/MEMORY.md` | QMT交易策略 |
| writer-agent | `/root/.openclaw/workspace-writer-agent/MEMORY.md` | 写作技能体系 |
| cognitive-agent | `/root/.openclaw/workspace-cognitive-agent/MEMORY.md` | 分析原则 |
| tech-explorer-agent | `/root/.openclaw/workspace-tech-explorer-agent/MEMORY.md` | 模型治理 |

---

## 共享记忆区

- **Evolution-Rules.md**: `/root/.openclaw/shared-memory/Evolution-Rules.md`
- **Error Patterns**: `/root/.openclaw/shared-memory/error-patterns.md`
- **Skill Router**: `/root/.openclaw/shared-memory/skill-router.json`
- **Watchdog Config**: `/root/.openclaw/shared-memory/watchdog.json`

---

## 记忆加载顺序

1. `core-shared.md`（共享核心，自动注入）
2. 各代理 `MEMORY.md`（特有决策，自动注入）
3. `memory/YYYY-MM-DD.md`（每日日志，按需检索）
4. `memory-system/`（程序记忆，按需检索）

---

## 最后更新

- **2026-04-30**: 初始版本
