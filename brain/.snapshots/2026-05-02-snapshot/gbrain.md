# GBrain

> Garry Tan（YC CEO）开源的个人 AI 大脑项目，核心思路是给 Agent 装一个"人生百科全书"——每个人/公司一页，持续更新，知识会化合。

## State
- **类型:** 外部项目 / AI Agent 记忆系统
- **开源地址:** github.com/garrytan/gbrain
- **stars:** 7.1k+
- **技术栈:** PGLite（嵌入式 Postgres + pgvector）/ Bun / Markdown 文件
- **模型要求:** Claude Opus 4.6 或 GPT-5.4 Thinking（小模型可能跑不动）
- **安装难度:** ~30 分钟（Agent 自动安装，用户只回答 API Key）

## What It Is
一句话：给你的 AI Agent 装一个长期记忆。每次对话先查上下文，对话结束后检测新实体并写回，越用越聪明。

核心架构：
- Brain Repo（Markdown 文件）= 事实来源，人类可直编
- GBrain（检索层）= PGLite + pgvector，零配置 2 秒就绪
- AI Agent（读写层）= 每条消息先读脑再写回

## Key Design: Compiled Truth + Timeline
每个页面分两栏：
- **上半部分**：当前最准确的认知，每次新信息进来直接重写
- **下半部分**：只追加的时间线日志，日期+来源+发生了什么

"现在什么情况？"→ 读上半部分。"之前发生了什么？"→ 读下半部分。

## Key Design: 梦境循环（Dream Cycle）
Agent 在用户睡觉时自动执行：
- Phase 1：扫描当天所有对话，检测新人/公司，无页面则创建
- Phase 2：找到断裂的交叉引用并修复
- Phase 3：碎片信息合并到对应页面，更新 Compiled Truth

Garry 原话："I wake up and the brain is smarter than when I went to sleep."

## Key Design: 六种感官（集成 recipe）
| 集成 | 功能 | 依赖 |
|------|------|------|
| Email-to-Brain | Gmail → 人物页面 | Credential Gateway |
| X-to-Brain | Twitter 监控 | X API Bearer Token |
| Calendar-to-Brain | Google Calendar → 可搜索每日页面 | Credential Gateway |
| Voice-to-Brain | 电话 → brain 页面 | Twilio + OpenAI Realtime |
| Meeting Sync | 会议转录导入 + 参会人传播 | Circleback |
| Public Tunnel | 固定 URL 用于 MCP + 语音 | ngrok |

## 与 OpenClaw 的差距
- 有完整的实体档案层（people/companies/concepts/ideas...）
- 有自动梦境循环自动补全实体
- 有 Enrichment Pipeline：每次信号触发自动更新实体页面
- 当前 OpenClaw 最缺的就是这层——实体知识层

## Assessment
- **Strengths:** 最完整的 Agent 记忆系统实现，工程化程度高，文档详尽
- **Gaps:** 安装复杂度较高，需要折腾 API Key，对普通用户有门槛
- **Net read:** GBrain 是"全知的百科全书"，我们当前是"勤奋的秘书"——差距在实体知识层的系统性

## See Also
- [[llm-wiki]]
- [[entity-detection]]

---

## Timeline
- **2026-04-13** | 机智流公众号文章详细介绍了 GBrain 架构 [来源: 石头哥推送文章]
- **2026-04-13** | tech-explorer-agent 阅读文章，与 GBrain 架构对比，发现最大差距在实体知识层 [来源: 本次对话分析]
