---
name: "diagnose-agent-crash-tool-failure-recovery"
description: "如何诊断和修复代理连续崩溃问题,特别是工具调用失败后返回空响应导致的会话中断。适用场景:代理突然停止响应、工具调用连续失败、返回空 assistant turn、会话状态异常、API 密钥错误但配置正确、Gateway 重启后服务不稳定。关键词:agent crash、tool failure、empty response、session diagnostic、API key missing、gateway restart、streaming enable、recovery protocol、tool priority。即使用户只是说'代理卡住了'或'没反应了',也应该触发此技能进行系统性诊断。"
metadata: { "openclaw": { "emoji": "🔧" } }
---

# 诊断和修复代理连续崩溃问题

帮助你系统性地诊断代理崩溃根因,建立工具失败恢复机制,防止空响应导致的会话中断。

## 何时使用此技能

- 代理在执行任务时突然停止响应,没有任何输出
- 工具调用连续失败后代理"放弃"执行
- 会话历史中出现空的 assistant turn (`content: []`)
- 代理报告 API 密钥缺失,但配置文件中密钥正确
- Gateway 重启后代理服务不稳定或初始化缓慢
- 需要为代理建立系统性的故障恢复协议

## 诊断步骤

### 1. 查看会话状态和历史

**为什么这样做**: 会话历史记录了代理崩溃前的完整执行链路,包括工具调用、失败原因、最后的响应内容。空响应 (`content: []`) 是崩溃的直接证据。

```bash
# 查看代理当前会话状态
openclaw sessions list --agent <agent-name>

# 查看会话历史(找到崩溃点)
openclaw sessions history --session <session-id>
```

**关键信息**:
- 会话状态: `running` / `failed` / `completed`
- 最后一条消息的 `content` 字段是否为空数组
- `stopReason` 字段: `stop` 表示正常结束, `error` 表示异常

### 2. 分析崩溃链路

**为什么这样做**: 崩溃通常不是单点故障,而是一系列失败的累积。找到第一个失败点和最后的放弃点,才能理解根本原因。

**典型崩溃链路**:
```
用户发起任务
  ↓
代理启动检查通过
  ↓
工具调用失败 1 (如: exec 命令参数错误)
  ↓
工具调用失败 2 (如: 目录不存在)
  ↓
工具调用失败 3 (如: 命令语法错误)
  ↓
返回空响应 (崩溃点)
  ↓
用户询问进度
  ↓
代理恢复,使用正确工具
```

**根本原因三层分析**:
- **第一层**: 工具调用失败后缺少恢复机制,连续失败后直接返回空内容
- **第二层**: 工具选择优先级不明确,应该用专用工具却用了通用命令
- **第三层**: 缺少"已知路径"的快速通道,每次都从头探索

### 3. 检查工具选择优先级

**为什么这样做**: 代理倾向于使用熟悉的通用工具 (如 `exec`),而不是专用工具 (如 `sessions_list`)。明确优先级可以避免不必要的失败。

**会话诊断工具优先级** (从高到低):
1. `sessions_list` - 查看会话状态 (第一优先级,最可靠)
2. `sessions_history` - 查看会话历史 (第二优先级,详细信息)
3. `read` - 读取会话文件 (第三优先级,需要知道路径)
4. `exec` - 执行 shell 命令 (最后手段,容易出错)

### 4. 建立工具失败恢复协议

**为什么这样做**: 单次工具失败是正常的 (网络抖动、参数错误等),但连续失败后"放弃"是不可接受的。恢复协议确保代理在失败后尝试替代方案。

在 `AGENTS.md` 中添加以下内容:

```markdown
### 工具失败恢复协议 (强制)
- 单个工具调用失败后,必须尝试至少 1 个替代方案
- 连续 2 次工具调用失败后,必须:
  1. 向用户说明当前卡点
  2. 列出已尝试的方法
  3. 询问用户是否继续尝试其他方法
- **严禁返回空 assistant turn** (`content: []`)

### 会话诊断工具优先级 (强制)
1. **sessions_list** - 查看会话状态 (第一优先级)
2. **sessions_history** - 查看会话历史 (第二优先级)
3. **read** - 读取会话文件 (第三优先级)
4. **exec** - 执行 shell 命令 (最后手段)
```

### 5. 启用 streaming (提升用户体验)

**为什么这样做**: streaming 让用户实时看到代理的执行进度,即使代理卡住也能看到它在做什么,避免"黑盒"假象。

检查并修改 `openclaw.json`:

```json
{
  "accounts": [
    {
      "name": "main",
      "agent": "general-agent",
      "streaming": true  // 添加或确认此字段
    }
  ],
  "channels": {
    "feishu": {
      "streaming": true  // 全局 streaming 设置
    }
  }
}
```

### 6. 重启 Gateway (让配置生效)

**为什么这样做**: `openclaw.json` 的修改需要 Gateway 重启才能生效。但 AGENTS.md 的修改立即生效 (每次会话都会读取)。

```bash
# 查找 Gateway 进程
ps aux | grep openclaw-gateway

# 重启 Gateway (父进程为 PID 1 会自动重启)
kill <gateway-pid>

# 验证新进程
ps aux | grep openclaw-gateway
```

**注意**: 不要使用 `pkill` (AGENTS.md 约束),使用 `kill <PID>` 更安全。

### 7. 记录教训到 MEMORY.md

**为什么这样做**: 记忆系统确保代理不会重复犯同样的错误。记录崩溃原因、修复方案和教训,供未来参考。

在 `MEMORY.md` 中添加:

```markdown
## YYYY-MM-DD - 代理连续崩溃修复

### 问题
在执行 [任务描述] 时,连续 N 次工具调用失败后返回空响应,导致会话崩溃。

### 根本原因
1. 工具选择错误: 应该用 [正确工具],实际用了 [错误工具]
2. 失败恢复缺失: 连续失败后没有尝试替代方案
3. 工具优先级不明确: [任务类型] 应优先用 [专用工具]

### 修复方案
1. AGENTS.md 添加"工具失败恢复协议"
2. 明确"[任务类型] 工具优先级"
3. 启用 streaming (实时进度可见)
4. 严禁返回空 assistant turn

### 教训
- 工具失败后必须尝试替代方案
- [任务类型] 优先用 [专用工具],不要盲目用 exec
- streaming 可以避免"卡住"的假象
```

## 常见陷阱和解决方案

### ❌ 陷阱 1: 连续使用同一个失败的工具

**为什么会失败**: 如果第一次 `exec` 失败是因为参数错误,第二次、第三次用同样的命令只会继续失败。

**✅ 正确做法**: 第一次失败后立即切换到替代工具 (如 `sessions_list`),或修改命令参数。

---

### ❌ 陷阱 2: 返回空响应后等待用户"唤醒"

**为什么会失败**: 空响应会导致会话中断,用户看到的是"代理卡住了",而不是"代理在等待"。

**✅ 正确做法**: 在 AGENTS.md 中明确禁止返回空 assistant turn,强制代理在失败后向用户说明情况。

---

### ❌ 陷阱 3: 盲目使用 `exec` 而不是专用工具

**为什么会失败**: `exec` 需要精确的命令语法和路径,容易出错。专用工具 (如 `sessions_list`) 封装了这些细节,更可靠。

**✅ 正确做法**: 为每种任务类型明确工具优先级,优先使用专用工具。

---

### ❌ 陷阱 4: Gateway 重启后立即测试

**为什么会失败**: Gateway 重启后需要 2-3 分钟初始化,立即测试可能遇到"API 密钥缺失"等临时错误。

**✅ 正确做法**: 重启后等待 3-5 分钟,或检查 Gateway 日志确认初始化完成。

---

### ❌ 陷阱 5: 忽略会话历史中的空响应

**为什么会失败**: 空响应是崩溃的直接证据,但容易被忽略 (因为它"什么都没有")。

**✅ 正确做法**: 主动搜索 `"content": []` 字段,定位崩溃点。

## 关键代码和配置

### AGENTS.md - 工具失败恢复协议

```markdown
### 工具失败恢复协议 (强制)
- 单个工具调用失败后,必须尝试至少 1 个替代方案
- 连续 2 次工具调用失败后,必须:
  1. 向用户说明当前卡点
  2. 列出已尝试的方法
  3. 询问用户是否继续尝试其他方法
- **严禁返回空 assistant turn** (`content: []`)

### 会话诊断工具优先级 (强制)
1. **sessions_list** - 查看会话状态 (第一优先级)
2. **sessions_history** - 查看会话历史 (第二优先级)
3. **read** - 读取会话文件 (第三优先级)
4. **exec** - 执行 shell 命令 (最后手段)
```

### openclaw.json - 启用 streaming

```json
{
  "accounts": [
    {
      "name": "main",
      "agent": "general-agent",
      "streaming": true
    }
  ],
  "channels": {
    "feishu": {
      "streaming": true
    }
  }
}
```

### 会话历史查询命令

```bash
# 查看代理当前会话状态
openclaw sessions list --agent <agent-name>

# 查看会话历史
openclaw sessions history --session <session-id>

# 搜索空响应 (崩溃点)
openclaw sessions history --session <session-id> | grep -A 5 '"content": \[\]'
```

### Gateway 重启命令

```bash
# 查找 Gateway 进程
ps aux | grep openclaw-gateway

# 重启 Gateway
kill <gateway-pid>

# 验证新进程
ps aux | grep openclaw-gateway
```

## 环境和前置条件

- **OpenClaw 版本**: 需要支持 `sessions_list` 和 `sessions_history` 工具
- **配置文件路径**:
  - `AGENTS.md`: `/root/AGENTS.md`
  - `openclaw.json`: `/root/.openclaw/openclaw.json`
  - `MEMORY.md`: `/root/MEMORY.md`
- **权限要求**: 需要读写配置文件和重启 Gateway 的权限
- **操作系统**: Linux (使用 `ps`, `kill`, `grep` 等命令)

## 诊断 API 密钥错误的特殊情况

### 问题: 代理报告"API 密钥缺失",但配置文件中密钥正确

**可能原因**:
1. **Gateway 重启后初始化延迟**: 重启后需要 2-3 分钟加载配置
2. **模型提供商临时故障**: API 服务短暂不可用后自动恢复
3. **配置热重载延迟**: 修改配置后 Gateway 未完全加载

**诊断步骤**:
```bash
# 1. 检查代理配置
openclaw config get agents.<agent-name>

# 2. 检查代理会话状态
openclaw sessions list --agent <agent-name>

# 3. 如果会话状态为 failed,查看会话历史
openclaw sessions history --session <session-id>

# 4. 检查 Gateway 启动时间
ps aux | grep openclaw-gateway
```

**时间线分析**:
```
T0: Gateway 重启
T0+1.5h: 用户报告"API 密钥缺失"
T0+2.5h: 检查发现代理已恢复正常
```

**结论**: Gateway 重启后初始化延迟约 1.5-2 小时,或模型提供商临时故障后自动恢复。

**解决方案**: 等待 3-5 分钟后重试,或检查 Gateway 日志确认初始化完成。