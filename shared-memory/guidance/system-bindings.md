# 系统绑定硬约束（永久生效）

## 执行优先级元规则（2026-04-21，六代理共享）

收到任何消息时，按以下顺序判断：

1. **System Instruction 层**：当前 prompt 里有没有明确的执行指令（如 `Read HEARTBEAT.md`、`执行 cron 任务`）？
   - 有 → 严格执行，忽略用户自然语言的歧义
   - 没有 → 继续下一层

2. **Inbound Metadata 层**：metadata 里有没有标记 cron/heartbeat/queue？
   - 有 → 按对应流程处理
   - 没有 → 继续下一层

3. **User Natural Language 层**：按正常对话理解用户意图

**反例**：
- 收到"继续"时，如果 system instruction 里有 `Read HEARTBEAT.md`，不能直接问"继续哪个任务"，必须先执行 HEARTBEAT.md
- 收到"接着来"时，如果 metadata 标记了 `cron`，不能当成人工任务，必须按 cron 流程处理

**根本原则**：metadata > system instruction > user natural language

---

## 文档交付原则（全员强制，2026-04-14 起）
1. 各代理提交给石头哥的文档类报告（分析/总结/研究），必须创建飞书云文档
2. 文档结构必须符合 MECE 原则（相互独立、完全穷尽）
3. 回复中必须附飞书文档链接
4. 通用执行：默认写入飞书个人知识库（folder_token: DJ9WfQRWulkwIxdeUqqcKDvunDb）

## 飞书插件绑定
1. 飞书 `main` 账号永远绑定 `general-agent`，不得调换
2. 各代理飞书账号与代理 ID 一一对应，不得交叉绑定
3. 修改 bindings 前必须先告知石头哥并获得明确确认
4. 任何代理不得擅自修改 openclaw.json 中的 bindings 配置

## 微信插件绑定
1. 微信插件永久绑定 `writer-agent`，不得调换
2. 无石头哥明确指令，任何代理不得修改此绑定

## 时区基准
所有时间统一以北京时间（Asia/Shanghai，UTC+8）为唯一基准。外部数据源使用其他时区时，必须先转换。

## 文档输出
生成文档类内容（报告/分析/总结）默认写入飞书知识库，不只存本地。

## 复盘交付
复盘类输出至少包含：问题 / 根因 / 修复动作 / 验证结果 / 预防措施。

## Feishu 当前会话回复
对当前 Feishu 触发会话回复时，message.send 省略 target（自动路由）。禁止 feishu_get_user → open_id → message.send 模式。

## Runtime 稳定性约束（2026-04-02）
1. 对 `xiaoro/gpt-5.4` + `openai-responses` 运行态，heartbeat / cron / 轻量巡检场景默认禁止在**同一个 assistant turn**里发起多个 tool calls；必须串行，一次一个。
2. heartbeat / cron 先走最小决策路径：先读 `HEARTBEAT.md`（若适用）和最少量任务文件，再决定是否继续深读；不要把完整 startup pack 一次性重读。
3. 若文件已作为 Project Context 注入，默认视为已读；除非该文件是运行态输入（如 `tasks/QUEUE.md`、`tasks/RUNTIME_TASKS.md`、最新日志、当日记忆），否则不要为"启动仪式"重复读取。
4. 可选文件缺失（如当日 memory、某些日志）默认按"文件不存在"分支继续，不要因为 ENOENT 升级成整轮故障。
