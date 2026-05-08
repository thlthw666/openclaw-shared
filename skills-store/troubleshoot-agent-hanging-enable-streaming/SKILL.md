---
name: "troubleshoot-agent-hanging-enable-streaming"
description: "如何诊断 OpenClaw 代理卡住无响应的问题，并为多个代理启用流式输出。适用于代理显示 running 状态但长时间无更新、工具调用成功后无后续响应、需要实时查看代理执行进度、配置流式输出后不生效等场景。关键词：代理卡住、agent hanging、streaming 配置、流式输出、会话状态异常、模型调用超时、上下文压缩、热重载配置、Gateway 重启规则。"
metadata: { "openclaw": { "emoji": "🔧" } }
---

# 诊断代理卡住问题并启用流式输出

帮助你快速定位 OpenClaw 代理无响应的根本原因，并正确配置流式输出以实时监控代理执行进度。

## 何时使用此技能

- 代理显示 `running` 状态但长时间（超过 5 分钟）无任何更新
- 工具调用（如 `read`、`edit`）成功后，代理没有后续响应
- 需要为多个代理统一启用流式输出功能
- 怀疑上下文爆满导致自动压缩失效
- 配置修改后不确定是否需要重启 Gateway

## 诊断步骤

### 1. 检查代理会话状态

首先确认代理的基本状态和上下文使用情况：

```bash
# 读取代理会话文件
cat ~/.openclaw/sessions/<agent-name>/<session-id>.json
```

关键指标：
- `status`: 应为 `running`，如果是 `idle` 说明已完成
- `updatedAt`: 最后更新时间，如果超过 10 分钟未更新则可能卡住
- `totalTokens`: 当前上下文 token 数
- `contextWindow`: 上下文窗口大小（如 1,000,000）

**判断逻辑**：
- 如果 `totalTokens / contextWindow < 80%`，说明**不是上下文爆满问题**
- 如果 `updatedAt` 距离当前时间超过 10 分钟，且 `status` 仍为 `running`，说明**代理可能卡住**

### 2. 检查最后的工具调用

查看代理最后执行的操作：

```bash
# 提取最后几条消息
cat ~/.openclaw/sessions/<agent-name>/<session-id>.json | jq '.messages[-5:]'
```

重点关注：
- 最后一条 `assistant` 消息的 `tool_use` 内容
- 工具调用是否有对应的 `tool_result`
- `tool_result` 的 `is_error` 字段是否为 `true`

**常见卡住场景**：
- ❌ 工具调用成功（有 `tool_result`），但之后没有新的 `assistant` 消息 → **模型调用可能超时**
- ❌ 最后一条消息是 `tool_use`，但没有 `tool_result` → **工具执行可能卡住**
- ❌ `tool_result` 显示 `is_error: true` → **工具执行失败，代理可能在重试**

### 3. 检查自动压缩配置

确认代理是否配置了合理的上下文压缩阈值：

```bash
# 读取配置文件
cat ~/.openclaw/config.json | jq '.agents["<agent-name>"].compaction'
```

**配置说明**：
- 如果代理未单独配置 `compaction`，会继承全局默认值 `maxActiveTranscriptBytes: "1mb"`
- 对于长上下文任务（如技能进化、深度分析），建议设置更大的阈值（如 `"5mb"` 或 `"10mb"`）

**为什么重要**：
- 压缩阈值太小会导致频繁压缩，影响代理推理连贯性
- 压缩阈值太大可能导致上下文爆满，触发模型调用失败

### 4. 检查流式输出配置

确认代理是否启用了流式输出：

```bash
# 检查全局和代理级别的 streaming 配置
cat ~/.openclaw/config.json | jq '{global: .streaming, agents: .agents | to_entries | map({key: .key, streaming: .value.streaming})}'
```

**配置逻辑**：
- 全局 `streaming: true` → 所有代理默认启用流式输出
- 代理级别 `streaming: false` → 覆盖全局配置，单独关闭
- 代理级别未配置 → 继承全局配置

**为什么重要**：
- 流式输出关闭时，用户只能在任务完全结束后才能看到结果
- 对于长任务（5-10 分钟），没有流式输出会让用户误以为代理卡住

### 5. 检查 Gateway 日志

查看是否有模型调用失败或超时的记录：

```bash
# 查看最近 50 条日志
journalctl -u openclaw-gateway -n 50 --no-pager
```

**关键错误信号**：
- `timeout` 或 `ETIMEDOUT` → 模型提供商响应超时
- `rate limit` → API 调用频率超限
- `context length exceeded` → 上下文超出模型限制
- `connection refused` → 模型提供商服务不可用

## 启用流式输出

### 修改配置文件

```bash
# 编辑配置文件
nano ~/.openclaw/config.json
```

**配置示例**：

```json
{
  "streaming": true,  // 全局启用
  "agents": {
    "stock-analyst-agent": {
      "streaming": true  // 显式启用（覆盖之前的 false）
    },
    "general-agent": {
      // 未配置，继承全局 true
    }
  }
}
```

**配置原则**：
- 优先使用全局 `streaming: true`，让所有代理默认启用
- 只在特殊情况下（如调试、性能测试）单独关闭某个代理的流式输出
- 修改后**无需重启 Gateway**，OpenClaw 支持热重载配置

### 验证配置生效

```bash
# 确认配置已更新
cat ~/.openclaw/config.json | jq '.streaming, .agents["stock-analyst-agent"].streaming'
```

**预期输出**：
```json
true
true
```

**测试方式**：
1. 向代理发送一个需要长时间处理的任务（如技能进化、深度分析）
2. 观察是否能实时看到进度更新（而非等任务完成后一次性返回）
3. 如果仍无流式输出，尝试发送 `/reset` 重置会话

## 常见问题与解决方案

### ❌ 代理显示 running 但长时间无更新

**原因**：
- 模型调用超时（ccvibe 等提供商响应慢）
- 会话状态异常（显示 `running` 但实际已停止）
- 工具调用成功后，模型未生成后续响应

**解决方案**：
1. ✅ 等待 2-3 分钟，可能模型正在处理中
2. ✅ 让用户发送 `/reset` 重置会话
3. ✅ 检查 Gateway 日志，确认是否有模型调用失败记录
4. ✅ 考虑切换到更稳定的模型提供商

### ❌ 工具调用成功后无后续响应

**原因**：
- 模型在生成下一步响应时超时
- 上下文太大导致模型推理变慢
- 流式输出未启用，用户看不到中间进度

**解决方案**：
1. ✅ 启用流式输出（参考上文配置步骤）
2. ✅ 检查上下文使用率，如果超过 80% 考虑手动触发压缩
3. ✅ 在代理的 AGENTS.md 中添加长任务进度汇报规则

### ❌ 配置修改后不生效

**原因**：
- 配置文件格式错误（JSON 语法错误）
- 会话缓存未刷新
- Gateway 未正确热重载配置

**解决方案**：
1. ✅ 验证 JSON 格式：`cat ~/.openclaw/config.json | jq .`
2. ✅ 让用户发送 `/reset` 重置会话
3. ✅ **禁止使用 `pkill Gateway`**（违反 AGENTS.md 铁规）
4. ✅ 如果确实需要重启，联系管理员使用正确的重启流程

### ❌ 自动压缩未生效

**原因**：
- 代理未配置 `compaction` 参数，继承了全局默认值（`1mb`）
- 压缩阈值设置过大，上下文未达到触发条件
- 压缩功能被禁用

**解决方案**：
1. ✅ 检查代理的 `compaction` 配置
2. ✅ 根据任务类型调整 `maxActiveTranscriptBytes`（长任务建议 `5mb` 以上）
3. ✅ 确认全局 `compaction.enabled` 为 `true`

## 关键配置示例

### 完整的六代理流式输出配置

```json
{
  "streaming": true,
  "agents": {
    "general-agent": {
      // 继承全局 streaming: true
    },
    "trend-agent": {
      // 继承全局 streaming: true
    },
    "stock-analyst-agent": {
      "streaming": true,  // 显式启用
      "compaction": {
        "maxActiveTranscriptBytes": "5mb"  // 长任务需要更大阈值
      }
    },
    "cognitive-agent": {
      // 继承全局 streaming: true
    },
    "tech-explorer-agent": {
      // 继承全局 streaming: true
    },
    "writer-agent": {
      // 继承全局 streaming: true
    }
  }
}
```

### Reset 命令配置

```json
{
  "resetCommands": ["/reset", "/new", "/newsession"]
}
```

## 环境与前置条件

- **OpenClaw 版本**：支持热重载配置的版本
- **配置文件路径**：`~/.openclaw/config.json`
- **会话文件路径**：`~/.openclaw/sessions/<agent-name>/<session-id>.json`
- **Gateway 进程**：通过 `ps aux | grep Gateway` 确认运行状态
- **必需工具**：`jq`（用于解析 JSON）

## 铁规

1. **禁止使用 `pkill Gateway`**：OpenClaw 支持热重载配置，修改配置后无需重启 Gateway
2. **配置修改后无需重启**：新配置会在下次会话自动生效，如需立即生效可用 `/reset`
3. **优先使用全局配置**：避免为每个代理单独配置 `streaming`，除非有特殊需求
4. **上下文压缩阈值因任务而异**：短任务（如简单查询）用默认 `1mb`，长任务（如技能进化）建议 `5mb` 以上

## Companion files

- `scripts/diagnose_agent_hanging.sh` — automation script
- `scripts/enable_streaming_all_agents.sh` — automation script