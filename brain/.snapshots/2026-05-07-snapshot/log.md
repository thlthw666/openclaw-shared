# Brain Log — 知识编译日志

> 全局知识编译追踪。所有 agent 的 ingest 和重大更新都必须记录于此。

---

## 记录格式

```
- **{YYYY-MM-DD}** | {Agent} | {操作类型} | {实体/主题} | {摘要} | [来源]
```

**操作类型：**
- `ingest` — 原始材料归档
- `update` — 实体文件更新
- `correct` — 结论修正
- `new_entity` — 新建实体
- `lint` — 健康检查
- `schema_evolve` — Schema 本身更新
- `snapshot` — 快照存档
- `revert` — 回滚到指定快照

---

## 2026-04 月

- **2026-04-14** | tech-explorer-agent | schema_evolve | brain | 首次建立 SCHEMA.md（知识编译操作契约） | [tech-explorer-agent]
- **2026-04-14** | tech-explorer-agent | ingest | 微信文章 | 提取《Karpathy LLM-Wiki Skill 已开源公开》→ 理解编译层原理 | [四分地公众号]
- **2026-04-14** | tech-explorer-agent | ingest | 微信文章 | 提取《模型的差距是10倍，脚手架的差距是100倍》→ Thin Harness / Fat Skills 框架 | [柯一下公众号]
- **2026-04-14** | tech-explorer-agent | update | 汤安/汤心 | 确认共同诊断：小孩（关注身高问题）| [石头哥告知]
- **2026-04-14** | tech-explorer-agent | update | concepts/LLM-Wiki | 更新 Compiled Truth：Schema 层是 Agent 操作契约，是核心缺失 | [两篇微信文章综合分析]
- **2026-04-14** | tech-explorer-agent | new_entity | concepts/Harness-Skills | 新建概念页：Thin Harness + Fat Skills = 复利飞轮 | [YC 100x 文章]
- **2026-04-14** | tech-explorer-agent | schema_evolve | brain | 建立 log.md、brain_ingest.py（含达尔文棘轮机制：snapshot/revert）、brain_lint.py、brain_query.py 基础设施 | [方案落地]
- **2026-04-14** | tech-explorer-agent | new_entity | concepts/真实数据分层 | 石头哥提出"真实数据分层"原理：L1 Trajectory > L2 聊天 > L3 报告 > L4 印象 | [石头哥]
- **2026-04-14** | tech-explorer-agent | schema_evolve | brain/SCHEMA.md | 新增第九节「达尔文进化机制」（棘轮+独立评分+双重评估+人在回路）| [达尔文.skill 文章 + 自知原则]

---

## 日志原则

1. **每次 ingest 必须记录** — originals/ 有文件，log.md 有对应行
2. **重大结论变更必须记录** — 不是所有更新都记，只记有实质意义的
3. **agent 必须标注** — 谁干的，出了什么问题，未来怎么改
4. **不看 log 不了解 brain 的演化历史** — log 是 brain 的 brain

---
- **2026-04-14** | tech-explorer-agent | snapshot | people/汤安.md | 手动快照 2026-04-14-20260414-071844 | [来源]

## 2026-04-15 检修

- **2026-04-15** | tech-explorer-agent | update | 自进化系统全面检修 | 修复 5 项关键断点：1) trajectory_logger.log() agent参数缺失 → 修；2) brain_snapshot.py重建并flat化；3) 每日01:00自动快照cron建立；4) 22:00达尔文评分cron重建；5) HEARTBEAT.md Trajectory调用修正 | [本次对话]
- **2026-04-15** | tech-explorer-agent | new_script | brain_snapshot.py | Brain每日自动快照脚本，支持--list/--prune，保留7天快照 | [skill-evolution-manager]
- **2026-04-15** | tech-explorer-agent | new_script | brain_lint.py v2 | 修复正则bug（章节词边界+日期格式），支持章节变体，SCHEMA.md同步更新，13/13 clean | [skill-evolution-manager]
- **2026-04-15** | tech-explorer-agent | new_script | side_query_audit.py v2 | 基于规则的风险分类器，CRITICAL/HIGH/LOW三级，API key检查接口已预留 | [skill-evolution-manager]
- **2026-04-15** | tech-explorer-agent | new_script | memory_compactor.py v3 | 渐进式三层压缩（L0完整/L1摘要/L2索引），支持--keep-evidence溯源行，23.6%压缩率 | [skill-evolution-manager]
- **2026-04-15** | tech-explorer-agent | new_script | .learnings/ | 经验沉淀库目录建立 + README模板 | [skill-evolution-manager]

- **2026-04-15** | tech-explorer-agent | new_entity | people/南怀瑾.md | 人物档案：1918-2012，国学大师，著述涵盖参同契/孟子/金刚经，养生功法是其最实用层面 | [微信文章+原著知识]
- **2026-04-15** | tech-explorer-agent | new_entity | concepts/南怀瑾养生体系.md | 五法完整解析：心肾相交睡觉法/顽空空字法/六闻一呸/左鼻右鼻/温脐法，含原理+操作+禁忌 | [微信文章+原著]

## 2026-04-29 Gateway 失联事故

**事件**：通用代理执行 `pkill -9 -f openclaw-gateway` 导致所有代理失联 19 分钟。

**根因**：
1. general-agent/AGENTS.md 缺少"禁止 pkill Gateway"的明确约束
2. shared-memory/guidance/dangerous-ops.md 未覆盖系统服务管理场景
3. 通用代理在调试 embedding 配置时，选择了错误的重启方式

**影响**：
- 12:03-12:22 所有代理失联
- general-agent 主会话标记为 failed
- systemd 自动恢复耗时 19 分钟

**修复**：
1. ✅ general-agent/AGENTS.md 新增"系统服务管理约束"章节
2. ✅ shared-memory/guidance/dangerous-ops.md 新增"系统服务管理红线"章节
3. ✅ 明确正确流程：doctor → 改配置 → systemctl restart → status 确认

**教训**：
- 系统级操作必须有显式约束，不能依赖"常识"
- 共享层规则必须覆盖所有高风险场景
- 配置变更必须走标准流程，不得走捷径


## 2026-04-29

- **新增**: `media/ai-era-knowledge-management-2026.md` — 《在AI时代，我们更加需要去做个人知识管理》核心洞察建档
  - 关联 concepts: llm-wiki-pattern, compiled-truth-timeline
  - 关联 originals: 离群值概念
  - 触发: tech-explorer-agent 深度分析，石头哥确认写入 Brain
