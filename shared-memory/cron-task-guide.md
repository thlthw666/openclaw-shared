# Cron 任务分类规范

> 创建时间：2026-05-08  
> 适用范围：六代理共享（general / trend / stock / writer / cognitive / tech）

---

## 一、任务分类体系

### 1.1 维护类（Maintenance）

**定义**：定期执行的系统维护任务，保持系统健康运行。

**调度方式**：`every`（固定间隔）或 `cron`（固定时间点）

**命名规范**：`{agent}-maintenance-{频率}`

**典型场景**：
- 记忆整理（memory consolidation）
- 技能图谱同步（skill graph sync）
- 日志压缩（log compression）
- 索引重建（index rebuild）

**配置示例**：
```json
{
  "name": "general-agent-maintenance-daily",
  "schedule": { "kind": "cron", "expr": "0 2 * * *", "tz": "Asia/Shanghai" },
  "payload": {
    "kind": "agentTurn",
    "message": "执行每日维护：1) 记忆整理 2) 技能图谱同步 3) 日志压缩",
    "model": "grok-4.20"
  },
  "sessionTarget": "isolated",
  "delivery": { "mode": "announce" }
}
```

**模型选择**：`grok-4.20`（轻量模型，成本低）

---

### 1.2 巡检类（Health Check）

**定义**：定期检查系统/服务健康状态，异常时才通知。

**调度方式**：`every`（高频巡检）或 `cron`（定时巡检）

**命名规范**：`{agent}-healthcheck-{目标}`

**典型场景**：
- 服务可用性监控（API / 数据库 / 外部服务）
- 磁盘空间检查
- 进程存活检查
- 熔断器状态检查

**配置示例**：
```json
{
  "name": "trend-agent-healthcheck-api",
  "schedule": { "kind": "every", "everyMs": 3600000 },
  "payload": {
    "kind": "agentTurn",
    "message": "检查以下服务是否在线：\n1. Tavily API\n2. SiliconFlow API\n\n如果全部正常，不要通知。只有挂了才通知，说明哪个挂了、返回了什么错误码。",
    "model": "grok-4.20"
  },
  "sessionTarget": "isolated",
  "delivery": { "mode": "announce" }
}
```

**关键原则**：
- ✅ **正常时静默**：不要每次都汇报"一切正常"
- ✅ **异常时详细**：说明哪个服务挂了、错误码、影响范围
- ✅ **高频巡检**：建议 30 分钟 - 1 小时一次

**模型选择**：`grok-4.20`（轻量模型）

---

### 1.3 报告类（Report）

**定义**：定期生成汇总报告，需要深度分析和结构化输出。

**调度方式**：`cron`（精确时间点）

**命名规范**：`{agent}-report-{周期}`

**典型场景**：
- 日报（daily report）
- 周报（weekly report）
- 月报（monthly report）
- 专项分析报告

**配置示例**：
```json
{
  "name": "general-agent-report-weekly",
  "schedule": { "kind": "cron", "expr": "0 10 * * 1", "tz": "Asia/Shanghai" },
  "payload": {
    "kind": "agentTurn",
    "message": "读取 memory/ 目录下最近 7 天的日志文件，整理成一份周报。包含：\n1. 本周完成的事项\n2. 进行中的项目\n3. 遇到的问题\n4. 下周计划\n\n格式简洁，用 bullet points。创建飞书文档并发送链接。",
    "model": "claude-sonnet-4-6"
  },
  "sessionTarget": "isolated",
  "delivery": { "mode": "announce" }
}
```

**关键原则**：
- ✅ **深度分析**：不是简单罗列，要有洞察和结论
- ✅ **结构化输出**：用清晰的章节和格式
- ✅ **可操作建议**：给出下一步行动建议

**模型选择**：`claude-sonnet-4-6`（需要深度分析能力）

---

### 1.4 提醒类（Reminder）

**定义**：一次性事件提醒，执行完自动删除。

**调度方式**：`at`（一次性定时）

**命名规范**：`reminder-{事件}`

**典型场景**：
- N 分钟后提醒
- 特定时间点提醒
- 临时事件通知

**配置示例**：
```json
{
  "name": "reminder-meeting",
  "schedule": { "kind": "at", "at": "2026-05-08T15:50:00+08:00" },
  "payload": { "kind": "systemEvent", "text": "⏰ 提醒：10 分钟后有会议" },
  "sessionTarget": "main"
}
```

**关键原则**：
- ✅ **一次性**：执行完自动删除，不占用长期资源
- ✅ **精确时间**：必须指定准确的时间点
- ✅ **简洁通知**：直接发送提醒文本，不需要复杂逻辑

**模型选择**：无需模型（`systemEvent` 直接注入消息）

---

## 二、配置最佳实践

### 2.1 时区陷阱（必读）

⚠️ **最常见踩坑：一定要设 `tz` 字段！**

```json
// ❌ 错误：不设 tz，默认 UTC，"早上 9 点"会变成北京时间下午 5 点
"schedule": { "kind": "cron", "expr": "0 9 * * *" }

// ✅ 正确：明确指定时区
"schedule": { "kind": "cron", "expr": "0 9 * * *", "tz": "Asia/Shanghai" }
```

### 2.2 Cron 表达式速查

```
0 9 * * *     每天早上 9 点
0 9 * * 1     每周一早上 9 点
0 9,18 * * *  每天 9 点和 18 点
*/30 * * * *  每 30 分钟
0 0 1 * *     每月 1 号零点
0 2 * * 0     每周日凌晨 2 点
```

### 2.3 执行模式选择

| 模式 | sessionTarget | payload.kind | 适用场景 |
|------|---------------|--------------|----------|
| 提醒 | `main` | `systemEvent` | 往主会话注入消息 |
| 操作 | `isolated` | `agentTurn` | 开独立 session 执行任务 |

⚠️ **约束**：
- `sessionTarget: "main"` 只能搭配 `systemEvent`
- `sessionTarget: "isolated"` 只能搭配 `agentTurn`
- 搞混会报错

### 2.4 模型成本优化

| 任务类型 | 推荐模型 | 成本 | 原因 |
|---------|---------|------|------|
| 维护类 | `grok-4.20` | 0.3x | 轻量操作，不需要深度推理 |
| 巡检类 | `grok-4.20` | 0.3x | 简单检查，快速响应 |
| 报告类 | `claude-sonnet-4-6` | 1x | 需要深度分析和结构化输出 |
| 提醒类 | 无需模型 | 0x | 直接注入消息 |

**实测数据**：合理分级后，定时任务总成本可降低 40-60%。

---

## 三、任务管理命令

### 3.1 查看所有任务

```bash
openclaw cron list
```

### 3.2 查看执行历史

```bash
openclaw cron runs --id <任务ID>
```

### 3.3 禁用任务（推荐，而不是删除）

```bash
openclaw cron edit <任务ID> --disable
```

**为什么禁用而不是删除**：
- 保留配置，方便后续重新启用
- 保留执行历史，便于排查问题
- 避免误删重要任务

### 3.4 手动触发任务（测试用）

```bash
openclaw cron trigger --id <任务ID>
```

---

## 四、现有任务重组建议

### 4.1 general-agent 任务清单

| 当前任务 | 分类 | 建议调整 |
|---------|------|---------|
| `general-agent-daily-maintenance-combined` | 维护类 | ✅ 保持，已合并优化 |
| （待补充）每日早报 | 报告类 | 🆕 新增，参考配置示例 |
| （待补充）服务巡检 | 巡检类 | 🆕 新增，监控关键服务 |

### 4.2 trend-agent 任务清单

| 当前任务 | 分类 | 建议调整 |
|---------|------|---------|
| `trend-heartbeat-4h` | 巡检类 | ✅ 保持，已优化 |
| `trend-heartbeat-watchdog` | 巡检类 | ✅ 保持，已优化 |
| （待补充）热点周报 | 报告类 | 🆕 新增，每周汇总热点趋势 |

### 4.3 其他代理任务

- **stock-analyst-agent**：建议增加"每日市场巡检"（巡检类）
- **writer-agent**：建议增加"每周写作总结"（报告类）
- **cognitive-agent**：建议增加"记忆健康检查"（巡检类）
- **tech-explorer-agent**：建议增加"技术趋势周报"（报告类）

---

## 五、故障排查清单

### 5.1 任务没有执行

**排查步骤**：
1. 检查任务是否被禁用：`openclaw cron list`
2. 检查时区配置：确认 `tz` 字段正确
3. 检查 cron 表达式：用在线工具验证表达式
4. 查看执行历史：`openclaw cron runs --id <任务ID>`

### 5.2 任务执行失败

**排查步骤**：
1. 查看错误日志：`openclaw cron runs --id <任务ID>`
2. 检查模型可用性：确认模型 API 正常
3. 检查 sessionTarget 和 payload.kind 是否匹配
4. 手动触发测试：`openclaw cron trigger --id <任务ID>`

### 5.3 任务执行但没有通知

**排查步骤**：
1. 检查 `delivery.mode`：确认为 `announce`
2. 检查消息路由：确认 Feishu/Discord 等渠道配置正常
3. 检查任务逻辑：巡检类任务正常时应该静默

---

## 六、版本历史

| 版本 | 日期 | 变更内容 |
|------|------|---------|
| v1.0 | 2026-05-08 | 初始版本，定义四类任务分类体系 |

---

## 七、参考资料

- OpenClaw Cron 官方文档：`/usr/lib/node_modules/openclaw/docs/cron.md`
- 微信文章：《OpenClaw 进阶配置完全教程（2026）》
- 本地配置：`~/.openclaw/openclaw.json` 中的 `cron` 字段
