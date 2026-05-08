---
name: "diagnose-agent-pause-workflow-status"
description: "如何诊断和理解采用暂停式工作流的 agent 运行状态。当你怀疑 agent 卡住、无响应、或不确定它是在等待还是真的停止工作时使用。适用场景包括：agent 长时间无输出、sessions_send 超时、子流程似乎停滞、skill-wiki-evolver 等编译流程看起来没有进展、或任何需要判断'agent 是卡住了还是在正常等待'的情况。关键词：agent 卡住、无响应、暂停式工作流、sessions_send 超时、LLM 推理等待、编译流程状态检查、唤醒 agent。"
metadata: { "openclaw": { "emoji": "🔍" } }
---

# 诊断暂停式工作流 Agent 的运行状态

帮助你判断一个采用暂停式工作流的 agent 是真的卡住了，还是在正常等待下一步指令或 LLM 响应。

## 何时使用此技能

- agent 长时间没有新输出，你怀疑它卡住了
- 尝试用 `sessions_send` 发送消息但超时
- agent 正在执行多步骤编译或处理流程（如 skill-wiki-evolver），不确定当前进度
- 需要区分"agent 在等待"和"agent 真的停止工作"这两种状态

## 核心概念：暂停式工作流

某些 agent 流程（如 skill-wiki-evolver）采用**暂停-继续**模式：
- 完成一个子任务后主动暂停
- 等待主会话完成 LLM 推理或其他操作
- 收到继续指令后恢复下一个子任务

这种设计是**有意为之**，不是 bug。理解这一点可以避免误判。

## 诊断步骤

### 1. 检查最新 session 状态

```bash
# 查看 agent 最近的 session
ls -lt ~/.openclaw/sessions/stock-analyst-agent/ | head -5
```

**为什么这样做**：确认是否有新 session 在运行，以及启动时间。如果最新 session 是几分钟前启动的，说明 agent 在活跃工作。

### 2. 读取最新的序列号文件

```bash
# 找到最新的 seq 文件
latest_seq=$(ls -t ~/.openclaw/sessions/stock-analyst-agent/<session_id>/ | grep '^[0-9]' | head -1)
cat ~/.openclaw/sessions/stock-analyst-agent/<session_id>/$latest_seq
```

**为什么这样做**：seq 文件记录了 agent 的每一步操作。最新的 seq 文件会告诉你：
- agent 最后在做什么
- 是否在读取/写入文件
- 是否在等待某个响应文件

**关键信息识别**：
- 如果看到 `read_file: /tmp/llm_compile_request_*.txt` → agent 正在读取编译请求
- 如果看到 `waiting for response file` → agent 在等待 LLM 推理结果
- 如果 seq 号在持续增长（如 131 → 142 → 148）→ agent 在正常推进

### 3. 检查是否有子进程在运行

```bash
ps aux | grep stock-analyst-agent | grep -v grep
```

**为什么这样做**：确认 agent 进程是否存在。如果没有子进程，说明 agent 可能在等待而不是执行计算密集型任务。

### 4. 理解 sessions_send 超时的含义

如果尝试发送消息时超时：

```bash
sessions_send stock-analyst-agent "status check"
# 如果超时...
```

**这通常意味着**：
- ✅ agent 正在执行 LLM 调用，无法立即响应中断（**正常行为**）
- ✅ 消息已成功入队，agent 会在当前任务完成后处理
- ❌ **不代表** agent 卡住或崩溃

**为什么会超时**：LLM 推理可能需要几十秒到几分钟，期间 agent 无法响应外部中断。这是设计使然，不是故障。

## 常见误判场景

### ❌ 误判：agent 卡住了
**现象**：
- 10 分钟没有新输出
- sessions_send 超时
- 最新 seq 文件显示在读取某个文件

**实际情况**：
- agent 在等待 LLM 推理完成
- 或在等待主会话写入响应文件
- 或在执行 `--compile-continue` 模式的下一步

**如何确认**：检查 seq 号是否在增长。如果从 131 → 142 → 148 持续推进，说明在正常工作。

### ✅ 正确判断：暂停式等待
**现象**：
- seq 文件显示 `waiting for response file`
- 或显示已完成某个编译任务
- sessions_send 超时但进程存在

**实际情况**：agent 在暂停点等待继续指令，这是正常的工作流状态。

## 关键文件路径

skill-wiki-evolver 流程中的临时文件：
- **编译请求文件**：`/tmp/llm_compile_request_<timestamp>.txt`
  - agent 读取这个文件获取下一个编译任务
- **响应文件**：`/tmp/llm_compile_response_<timestamp>.txt`
  - 主会话将 LLM 推理结果写入这里
  - agent 读取后继续下一步

**为什么重要**：如果 agent 在反复检查这些文件路径，说明它在等待响应文件出现。

## 何时需要人工干预

只有以下情况才需要手动干预：

1. **seq 号长时间不增长**（超过 30 分钟）且进程不存在
2. **错误日志**中出现 crash 或 exception
3. **明确的死锁信号**：如循环读取同一个不存在的文件超过 100 次

**大多数情况下**，只需等待 agent 自己完成当前任务。

## 环境和前置条件

- OpenClaw sessions 系统
- agent 使用暂停式工作流（如 skill-wiki-evolver）
- 访问 `~/.openclaw/sessions/` 目录的权限
- 基本的 shell 命令（ls, cat, ps, grep）

## 实战案例

**场景**：用户担心投资代理卡住

**诊断过程**：
1. 检查最新 session：19:03 启动，正在运行
2. 读取 seq 131：已完成 20 个知识点编译
3. 读取 seq 142：正在检查文件路径
4. 尝试 sessions_send：超时
5. 检查子进程：无子进程
6. 读取 seq 148：正在读取新的编译请求文件

**结论**：agent 运行正常，两次超时是因为正在执行 LLM 推理。无需干预。

**关键洞察**：seq 号从 131 → 142 → 148 持续增长，证明 agent 在推进工作，不是卡住。
```

## Companion files

- `scripts/diagnose_agent_status.sh` — automation script
- `references/openclaw-sessions-file-structure.md` — reference documentation
- `references/sessions-send-timeout-explained.md` — reference documentation