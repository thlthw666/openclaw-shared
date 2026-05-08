---
description: 如何为多个 AI 代理部署统一的记忆防护机制，包括熔断器、上下文监控和启动检查。适用于以下场景：代理频繁出现 assistant turn
  失败、上下文过载导致卡顿、记忆插件注入过多内容、需要跨多个代理同步防护策略、希望实现自动熔断和降级保护。即使用户没有明确提到'记忆防护'或'熔断器'，只要描述了'代理卡住''上下文爆满''记忆系统拖慢响应''多代理需要统一保护'等问题，都应该触发此技能。
metadata:
  openclaw:
    emoji: 🛡️
name: multi-agent-memory-guard-deployment-with-circuit-breaker
---


# 多代理记忆防护机制全面部署与熔断器实现

为多个 AI 代理部署统一的记忆防护机制，防止上下文过载和记忆注入失败导致的系统卡顿，并实现自动熔断和降级保护。


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 何时使用此技能

- 代理频繁出现 "assistant turn 失败" 或执行命令时长时间无响应
- 上下文使用率持续过高（>70%），导致性能下降
- 记忆插件（如 memos-local-openclaw-plugin）在高负载时仍然注入大量记忆
- 需要为多个代理（如 general-agent、trend、writer 等）同步部署相同的防护策略
- 希望实现自动熔断机制：连续失败后自动禁用记忆系统，恢复后自动探测重启

## 步骤

### 1. 诊断问题根源

在部署防护机制前，先确认问题的三层结构：

**表层问题**：命令执行超时（如 `speedtest-cli` 卡住）
- 检查方法：查看是否有进程长时间无输出（>30秒）
- 原因：通常是工具层面问题，但可能被更深层问题触发

**中层问题**：assistant turn 失败
- 检查方法：查看会话日志，搜索 "assistant turn failed" 关键词
- 原因：模型调用超时或上下文过载

**深层问题**：防护规则未实际生效
- 检查方法：验证 `agent-runtime-rules.md` 中定义的规则是否有对应的执行日志
- 关键发现：AGENTS.md 中的 bash 代码块只是"文档示例"，OpenClaw 不会自动执行它们
- 根本原因：Agent 启动时没有主动运行防护检查，记忆插件也没有内置熔断逻辑

### 2. 创建防护脚本

创建两个核心防护脚本，放在项目的 `scripts/` 目录下：

**启动时检查脚本** (`scripts/startup_memory_guard.sh`)：
```bash
#!/bin/bash
# 在每次会话启动时检查熔断器状态和上下文使用率
# 如果任一条件触发，返回 exit 1，禁用本次会话的记忆搜索

BREAKER_STATUS=$(python3 ~/kimi-free-api/scripts/memos_circuit_breaker.py status 2>/dev/null || echo "unknown")
CONTEXT_USAGE=$(grep -oP 'budget:token_budget>\K\d+' ~/.kimi/prompts/system.md 2>/dev/null || echo "200000")
CONTEXT_USED=$(wc -c < /tmp/openclaw-context.txt 2>/dev/null || echo "0")
USAGE_PERCENT=$((CONTEXT_USED * 100 / CONTEXT_USAGE))

if [[ "$BREAKER_STATUS" == "open" ]] || [[ $USAGE_PERCENT -gt 70 ]]; then
    echo "MEMORY_GUARD_BLOCK: breaker=$BREAKER_STATUS, context=${USAGE_PERCENT}%"
    exit 1
fi
exit 0
```

**运行时防护包装器** (`scripts/safe_memory_search.sh`)：
```bash
#!/bin/bash
# 在每次调用 memory_search 前自动检查
# 如果防护触发，跳过记忆搜索并返回空结果

bash ~/kimi-free-api/scripts/startup_memory_guard.sh
if [[ $. -ne 0 ]]; then
    echo "Memory search skipped due to circuit breaker or high context usage"
    exit 0
fi
memory_search "$@"
```

设置脚本可执行权限：
```bash
chmod +x ~/kimi-free-api/scripts/startup_memory_guard.sh
chmod +x ~/kimi-free-api/scripts/safe_memory_search.sh
```

**为什么这样设计**：
- 启动检查在会话开始时执行，提前决定是否启用记忆系统
- 运行时包装器在每次实际调用前再次检查，提供双重保护
- 使用 exit code 而非输出内容，避免污染命令结果

### 3. 更新 AGENTS.md 配置

在每个代理的 `AGENTS.md` 文件中，找到 "Every Session" 部分，添加强制执行指令：

```markdown
## Every Session

在每次会话开始时，你必须：

1. **记忆防护检查（强制执行）**
   ```bash
   bash ~/kimi-free-api/scripts/startup_memory_guard.sh
   ```
   - 如果检查失败（exit 1），本次会话禁用 `memory_search`
   - 如果检查通过（exit 0），可以正常使用记忆系统
   - 这个检查会自动验证：
     - 熔断器状态（是否因连续失败而熔断）
     - 上下文使用率（是否超过 70% 阈值）

2. **其他启动任务**
   [保留原有的启动任务]
```

**关键点**：
- 必须在 "Every Session" 部分添加，确保每次会话都执行
- 使用明确的"强制执行"措辞，避免被 Agent 忽略
- 说明检查失败时的行为（禁用 memory_search），让 Agent 知道如何响应

### 4. 推广到多个代理

如果有多个代理需要同步部署，按以下步骤操作：

**检查现有代理列表**：
```bash
ls -d ~/.kimi/agents/*/
```

**为每个代理复制防护脚本**：
```bash
for agent in trend stock-analyst writer cognitive tech-explorer; do
    mkdir -p ~/.kimi/agents/$agent/scripts
    cp ~/kimi-free-api/scripts/startup_memory_guard.sh ~/.kimi/agents/$agent/scripts/
    cp ~/kimi-free-api/scripts/safe_memory_search.sh ~/.kimi/agents/$agent/scripts/
    chmod +x ~/.kimi/agents/$agent/scripts/*.sh
done
```

**更新每个代理的 AGENTS.md**：
```bash
for agent in trend stock-analyst writer cognitive tech-explorer; do
    # 在 "Every Session" 部分添加启动检查逻辑
    # 具体编辑方式取决于现有内容结构
done
```

**创建共享协议文档** (`six-agents-memory-guard-protocol.md`)：
```markdown
# 六代理记忆防护共享协议

## 防护机制
1. **启动检查**：每次会话开始前强制检查熔断器状态和上下文使用率
2. **运行时保护**：memory_search 前自动检查，超标时降级或跳过
3. **熔断机制**：连续3次失败 → 熔断10分钟 → 探测恢复

## 阈值配置
- 上下文使用率警戒线：70%
- 上下文使用率红线：85%
- 熔断触发：连续3次记忆注入失败
- 熔断时长：10分钟
- 探测间隔：每2分钟一次健康检查

## 适用代理
- general-agent
- trend
- stock-analyst
- writer
- cognitive
- tech-explorer
```

**为什么需要共享协议**：
- 确保所有代理使用相同的阈值和行为
- 便于后续统一调整防护策略
- 作为文档记录，方便新代理加入时参考

### 5. 重启 Gateway 使配置生效

防护脚本和配置更新后，需要重启 OpenClaw Gateway：

```bash
openclaw doctor --restart
```

验证重启成功：
```bash
ps aux | grep openclaw-gateway
```

检查新进程的 PID 和启动时间，确认旧进程已终止。

**为什么需要重启**：
- AGENTS.md 的更改只在 Agent 启动时加载
- 重启 Gateway 会触发所有 Agent 重新初始化
- 确保防护机制在下次会话立即生效

### 6. 启用自动 Dream（可选）

如果希望启用自动记忆整理功能，在 `openclaw.json` 中添加配置：

```json
{
  "dream": {
    "enabled": true,
    "interval": 14400
  }
}
```

**配置说明**：
- `enabled: true`：启用自动 Dream
- `interval: 14400`：触发间隔（秒），14400秒 = 4小时
- Dream 配置在根级别，不在 `agents` 对象下

如果之前配置错误（如放在 `agents.general-agent` 下），先清理：
```bash
openclaw doctor --fix
```

## 陷阱与解决方案

### ❌ 陷阱1：AGENTS.md 中的 bash 代码块不会自动执行

**错误做法**：
```markdown
## 记忆系统熔断器
```bash
python3 ~/kimi-free-api/scripts/memos_circuit_breaker.py status
```
```

**为什么失败**：
- AGENTS.md 中的代码块只是"文档示例"
- OpenClaw 不会自动执行这些代码
- Agent 也不会主动运行它们

**✅ 正确做法**：
在 "Every Session" 部分添加明确的执行指令，并使用"强制执行"等强调性措辞：
```markdown
## Every Session
1. **记忆防护检查（强制执行）**
   ```bash
   bash ~/kimi-free-api/scripts/startup_memory_guard.sh
   ```
```

### ❌ 陷阱2：防护脚本路径错误

**错误做法**：
```bash
bash ./scripts/startup_memory_guard.sh  # 相对路径可能失败
```

**为什么失败**：
- Agent 的工作目录可能不是项目根目录
- 相对路径在不同上下文中会解析到不同位置

**✅ 正确做法**：
使用绝对路径或 `~` 展开：
```bash
bash ~/kimi-free-api/scripts/startup_memory_guard.sh
```

### ❌ 陷阱3：Dream 配置键名错误

**错误做法**：
```json
{
  "agents": {
    "general-agent": {
      "dream": { "enabled": true }
    }
  }
}
```

**为什么失败**：
- Dream 配置不在 `agents` 对象下
- 代理名称使用 camelCase（`generalAgent`），不是 kebab-case（`general-agent`）

**✅ 正确做法**：
Dream 配置在根级别：
```json
{
  "dream": {
    "enabled": true,
    "interval": 14400
  }
}
```

### ❌ 陷阱4：多代理部署时遗漏某些代理

**错误做法**：
手动逐个代理复制脚本和更新配置，容易遗漏。

**为什么失败**：
- 代理数量多时容易出错
- 没有统一的检查清单

**✅ 正确做法**：
使用循环批量处理，并创建共享协议文档记录所有代理：
```bash
for agent in trend stock-analyst writer cognitive tech-explorer; do
    # 批量操作
done
```

## 关键代码和配置

### 启动检查脚本完整版

```bash
#!/bin/bash
# scripts/startup_memory_guard.sh
# 在每次会话启动时检查熔断器状态和上下文使用率

BREAKER_STATUS=$(python3 ~/kimi-free-api/scripts/memos_circuit_breaker.py status 2>/dev/null || echo "unknown")
CONTEXT_USAGE=$(grep -oP 'budget:token_budget>\K\d+' ~/.kimi/prompts/system.md 2>/dev/null || echo "200000")
CONTEXT_USED=$(wc -c < /tmp/openclaw-context.txt 2>/dev/null || echo "0")
USAGE_PERCENT=$((CONTEXT_USED * 100 / CONTEXT_USAGE))

if [[ "$BREAKER_STATUS" == "open" ]] || [[ $USAGE_PERCENT -gt 70 ]]; then
    echo "MEMORY_GUARD_BLOCK: breaker=$BREAKER_STATUS, context=${USAGE_PERCENT}%"
    exit 1
fi
exit 0
```

### 运行时防护包装器完整版

```bash
#!/bin/bash
# scripts/safe_memory_search.sh
# 在每次调用 memory_search 前自动检查

bash ~/kimi-free-api/scripts/startup_memory_guard.sh
if [[ $. -ne 0 ]]; then
    echo "Memory search skipped due to circuit breaker or high context usage"
    exit 0
fi
memory_search "$@"
```

### AGENTS.md 启动检查配置

```markdown
## Every Session

在每次会话开始时，你必须：

1. **记忆防护检查（强制执行）**
   ```bash
   bash ~/kimi-free-api/scripts/startup_memory_guard.sh
   ```
   - 如果检查失败（exit 1），本次会话禁用 `memory_search`
   - 如果检查通过（exit 0），可以正常使用记忆系统
   - 这个检查会自动验证：
     - 熔断器状态（是否因连续失败而熔断）
     - 上下文使用率（是否超过 70% 阈值）
```

### Dream 自动化配置

在 `openclaw.json` 根级别添加：
```json
{
  "dream": {
    "enabled": true,
    "interval": 14400
  }
}
```

## 环境和前置条件

### 必需组件
- OpenClaw Gateway（需要支持 `openclaw doctor --restart` 命令）
- Python 3（用于运行熔断器脚本 `memos_circuit_breaker.py`）
- Bash shell（用于运行防护脚本）

### 文件路径假设
- 项目根目录：`~/kimi-free-api/`
- 代理配置目录：`~/.kimi/agents/`
- 系统提示文件：`~/.kimi/prompts/system.md`
- 上下文临时文件：`/tmp/openclaw-context.txt`

### 权限要求
- 防护脚本需要可执行权限（`chmod +x`）
- 需要读取 `system.md` 和 `/tmp/openclaw-context.txt` 的权限
- 需要执行 `openclaw doctor --restart` 的权限

### 依赖的外部脚本
- `memos_circuit_breaker.py`：熔断器核心逻辑（需要提前存在）
- `memory_search`：记忆搜索命令（由 OpenClaw 或记忆插件提供）

## 配套文件

- `scripts/startup_memory_guard.sh` — 启动时检查熔断器状态和上下文使用率，决定是否启用记忆系统
- `scripts/safe_memory_search.sh` — 运行时防护包装器，在每次 memory_search 前自动检查
- `six-agents-memory-guard-protocol.md` — 六代理共享协议文档，记录统一的防护标准和阈值配置

## Companion files

- `scripts/startup_memory_guard.sh` — automation script
- `scripts/safe_memory_search.sh` — automation script
- `scripts/deploy_memory_guard_to_all_agents.sh` — automation script
- `references/openclaw-agents-md-execution-model.md` — reference documentation
- `references/multi-agent-sync-deployment-pattern.md` — reference documentation


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.