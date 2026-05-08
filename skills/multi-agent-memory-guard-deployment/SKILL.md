---
name: "multi-agent-memory-guard-deployment"
description: "多代理记忆防护机制的完整部署方案。当你需要为多个AI代理部署统一的记忆管理和防护机制时使用，特别是遇到'assistant turn失败'、上下文过载、记忆注入导致的卡顿问题时。适用场景包括：诊断代理频繁失败的根本原因、部署记忆熔断器、启用语义搜索(Memory Search)、配置自动Dream功能、同步多代理配置、Gateway重启后的验证。关键词：记忆插件故障、上下文爆满、熔断器未生效、防护规则不执行、memos-local-openclaw-plugin、auto-recall过载、多代理配置同步、Memory Search启用、embedding API配置、Dream自动触发。"
metadata: { "openclaw": { "emoji": "🛡️" } }
---

# 多代理记忆防护机制全面部署

为多个AI代理部署统一的记忆管理、熔断保护和语义搜索功能，解决因记忆过载导致的频繁失败问题。

## 何时使用此技能

- 代理频繁出现"assistant turn failed"或响应超时
- 怀疑记忆插件在上下文过载时仍然注入大量历史记忆
- 发现防护规则已定义但从未实际执行
- 需要为多个代理同步记忆管理配置
- 想启用语义搜索(Memory Search)功能但不确定如何配置
- 需要诊断"卡住"问题的真正根源（模型、配置还是记忆插件）

## 核心步骤

### 1. 诊断根本原因

在修复之前，必须先理解问题的三层结构：

**表层问题**：某个具体操作超时（如测速、命令执行）
**中层问题**：assistant turn失败，模型调用超时
**深层问题**：防护规则从未实际生效

关键诊断命令：
```bash
# 检查熔断器状态
python3 ~/openclaw/scripts/memos_circuit_breaker.py --check

# 检查上下文使用率
# 在代理对话中直接询问当前上下文百分比

# 检查Gateway日志
tail -100 /tmp/openclaw-gateway.log | grep -i "error\|timeout\|failed"

# 检查是否有熔断器日志（如果没有，说明规则从未执行）
ls -lh ~/openclaw/logs/memos_circuit_breaker.log
```

**为什么防护规则不生效**：AGENTS.md中的bash代码块只是"文档示例"，OpenClaw不会自动执行。需要在"Every Session"部分添加强制执行指令，让代理在每次启动时主动调用这些检查。

### 2. 创建防护脚本

为每个代理创建两个防护脚本：

**启动时检查脚本** (`scripts/startup_memory_guard.sh`)：
```bash
#!/bin/bash
# 在每次会话开始前检查熔断器状态和上下文使用率
# 如果熔断器触发或上下文>70%，禁用memory_search

SCRIPT_DIR="$HOME/openclaw/scripts"

# 检查熔断器状态
python3 "$SCRIPT_DIR/memos_circuit_breaker.py" --check
BREAKER_STATUS=$?

if [ $BREAKER_STATUS -ne 0 ]; then
    echo "⚠️ MEMORY_GUARD: Circuit breaker triggered, disabling memory_search for this session"
    exit 1
fi

# 检查上下文使用率（需要从Gateway API获取，这里简化为示例）
# 实际实现中，可以调用Gateway的状态接口
CONTEXT_USAGE=$(curl -s http://localhost:8080/api/context/usage 2>/dev/null | jq -r '.percentage' || echo "0")

if [ "$CONTEXT_USAGE" -gt 70 ]; then
    echo "⚠️ MEMORY_GUARD: Context usage ${CONTEXT_USAGE}%, disabling memory_search for this session"
    exit 1
fi

echo "✅ MEMORY_GUARD: All checks passed (breaker: OK, context: ${CONTEXT_USAGE}%)"
exit 0
```

**运行时防护脚本** (`scripts/safe_memory_search.sh`)：
```bash
#!/bin/bash
# 在每次调用memory_search前自动检查
# 超过阈值时自动跳过，避免进一步加重上下文负担

QUERY="$1"
SCRIPT_DIR="$HOME/openclaw/scripts"

# 快速检查上下文使用率
CONTEXT_USAGE=$(curl -s http://localhost:8080/api/context/usage 2>/dev/null | jq -r '.percentage' || echo "0")

if [ "$CONTEXT_USAGE" -gt 70 ]; then
    echo "⚠️ MEMORY_GUARD: Context usage ${CONTEXT_USAGE}%, skipping memory search to prevent overload"
    echo "[]"  # 返回空结果
    exit 0
fi

# 上下文安全，执行正常的memory_search
memory_search "$QUERY"
```

为脚本设置可执行权限：
```bash
chmod +x ~/openclaw/agents/*/scripts/startup_memory_guard.sh
chmod +x ~/openclaw/agents/*/scripts/safe_memory_search.sh
```

### 3. 更新AGENTS.md配置

在每个代理的AGENTS.md中，找到"Every Session"部分，添加强制执行指令：

```markdown
## Every Session

**MANDATORY STARTUP CHECK**:
Before processing any user request, you MUST run:
```bash
bash ~/openclaw/agents/general-agent/scripts/startup_memory_guard.sh
```

If this check fails, you MUST disable `memory_search` for this session and rely only on conversation history.

**WHY**: This prevents memory overload when context is already high or the circuit breaker has triggered due to repeated failures.
```

**关键点**：
- 使用"MANDATORY"和"MUST"强调这不是可选的
- 解释"WHY"让代理理解执行的必要性
- 明确失败时的降级策略（禁用memory_search）

### 4. 同步到多个代理

如果有多个代理需要同步配置：

```bash
# 定义代理列表
AGENTS=(
    "general-agent"
    "trend-agent"
    "stock-analyst-agent"
    "writer-agent"
    "cognitive-agent"
    "tech-explorer-agent"
)

# 为每个代理复制防护脚本
for agent in "${AGENTS[@]}"; do
    AGENT_DIR="$HOME/openclaw/agents/$agent"
    mkdir -p "$AGENT_DIR/scripts"
    
    # 复制防护脚本
    cp ~/openclaw/agents/general-agent/scripts/startup_memory_guard.sh "$AGENT_DIR/scripts/"
    cp ~/openclaw/agents/general-agent/scripts/safe_memory_search.sh "$AGENT_DIR/scripts/"
    
    # 设置可执行权限
    chmod +x "$AGENT_DIR/scripts/"*.sh
    
    echo "✅ Deployed memory guard to $agent"
done
```

然后手动更新每个代理的AGENTS.md，添加"MANDATORY STARTUP CHECK"部分。

### 5. 创建共享协议文档

创建 `six-agents-memory-guard-protocol.md` 记录防护机制的共识：

```markdown
# 六代理记忆防护共享协议

## 防护机制三层架构

1. **启动检查**：每次会话开始前强制检查熔断器状态和上下文使用率
2. **运行时保护**：memory_search前自动检查，超标时降级或跳过
3. **熔断机制**：连续3次失败 → 熔断10分钟 → 探测恢复（R-MEMOS-01/02/03）

## 部署状态

- ✅ general-agent
- ✅ trend-agent
- ✅ stock-analyst-agent
- ✅ writer-agent
- ✅ cognitive-agent
- ✅ tech-explorer-agent

## 关键文件

- 防护脚本：`~/openclaw/agents/{agent-name}/scripts/startup_memory_guard.sh`
- 熔断器脚本：`~/openclaw/scripts/memos_circuit_breaker.py`
- 配置文件：`~/openclaw/openclaw.json`

## 触发条件

- 上下文使用率 > 70%：禁用memory_search
- 熔断器触发：禁用memory_search 10分钟
- 连续3次assistant turn失败：触发熔断器

## 恢复机制

- 熔断10分钟后自动探测恢复
- 上下文降至60%以下后自动恢复memory_search
```

### 6. 启用Memory Search（可选）

如果需要启用语义搜索功能，修改 `openclaw.json`：

```json
{
  "memorySearch": {
    "enabled": true,
    "provider": "openai",
    "model": "BAAI/bge-m3",
    "baseURL": "https://api.siliconflow.cn/v1",
    "apiKey": "your-api-key-here"
  }
}
```

**注意事项**：
- 启用后会增加API调用成本（每次记忆搜索需要embedding调用）
- 使用OpenAI兼容的API格式
- SiliconFlow提供BAAI/bge-m3 embedding模型
- 配置后需要重启Gateway才能生效

验证Memory Search是否生效：
```bash
# 在代理对话中执行
memory_search("测试查询")
```

如果返回相关记忆片段，说明配置成功。

### 7. 配置Auto-Dream（可选）

在每个代理的HEARTBEAT.md中添加Auto-Dream配置：

```bash
## Auto-Dream v2

LAST_DREAM=$(stat -c %Y ~/openclaw/logs/dream.log 2>/dev/null || echo 0)
NOW=$(date +%s)

if [[ $((NOW - LAST_DREAM)) -gt 14400 ]]; then
    echo "🌙 Triggering Dream cycle (>4h since last)"
    python3 ~/openclaw/scripts/entity_extraction.py --dream-cycle
    touch ~/openclaw/logs/dream.log
fi
```

**为什么需要Auto-Dream**：定期整理记忆，提取实体关系，避免记忆碎片化。

### 8. 重启Gateway并验证

```bash
# 找到Gateway进程
ps aux | grep openclaw-gateway

# 终止旧进程
kill <PID>

# 启动新进程
cd ~/openclaw
nohup ./openclaw-gateway > /tmp/openclaw-gateway.log 2>&1 &

# 等待2-3分钟让Gateway完成初始化
sleep 180

# 验证Gateway状态
ps aux | grep openclaw-gateway
tail -50 /tmp/openclaw-gateway.log
```

**重要**：Gateway重启后需要2-5分钟初始化（加载配置、连接模型、初始化插件）。在此期间发送消息可能会延迟响应，这不是"卡住"，而是正常的启动延迟。

## 常见陷阱与解决方案

### ❌ 陷阱1：防护规则已定义但从未执行

**现象**：AGENTS.md中有完整的熔断器检查逻辑，但从未生成熔断器日志

**原因**：AGENTS.md中的bash代码块只是"文档示例"，OpenClaw不会自动执行

**✅ 解决方案**：在"Every Session"部分添加"MANDATORY STARTUP CHECK"强制执行指令，让代理在每次启动时主动调用检查脚本

### ❌ 陷阱2：auto-recall无法拦截

**现象**：即使上下文过载，记忆插件仍然自动注入大量历史记忆

**原因**：`memos-local-openclaw-plugin`的`auto-recall`是插件自动触发的，Agent层面无法直接干预

**✅ 解决方案**：
1. 在启动时检查上下文使用率，如果过高则禁用memory_search
2. 使用`safe_memory_search.sh`包装器，在每次调用前检查
3. 长期方案：修改插件代码，在`auto-recall`逻辑中内置熔断检查

### ❌ 陷阱3：Gateway重启后误判为"卡住"

**现象**：Gateway重启后2-5分钟内，消息无响应或响应延迟

**原因**：Gateway需要时间加载配置、连接模型、初始化插件

**✅ 解决方案**：
- 重启后等待3-5分钟再发消息
- 检查Gateway进程状态和CPU使用率（初始化阶段CPU会较高）
- 查看日志确认是否真的卡住（有error/timeout）还是只是初始化延迟

### ❌ 陷阱4：Memory Search配置错误

**现象**：启用Memory Search后，代理报错或无法返回搜索结果

**原因**：
- API Key未配置或已过期
- baseURL配置错误
- embedding模型不支持

**✅ 解决方案**：
```bash
# 测试embedding API是否可用
curl -X POST "https://api.siliconflow.cn/v1/embeddings" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"BAAI/bge-m3","input":"test query"}'

# 如果返回embedding向量，说明API配置正确
```

### ❌ 陷阱5：脚本权限问题

**现象**：防护脚本存在但无法执行

**原因**：脚本没有可执行权限

**✅ 解决方案**：
```bash
chmod +x ~/openclaw/agents/*/scripts/*.sh
```

## 关键代码与配置

### 熔断器检查脚本

完整的 `memos_circuit_breaker.py` 应该包含：

```python
#!/usr/bin/env python3
import sys
import time
import json
from pathlib import Path

BREAKER_FILE = Path.home() / "openclaw" / "logs" / "circuit_breaker_state.json"
FAILURE_THRESHOLD = 3
BREAKER_DURATION = 600  # 10分钟

def load_state():
    if not BREAKER_FILE.exists():
        return {"failures": 0, "breaker_until": 0}
    with open(BREAKER_FILE) as f:
        return json.load(f)

def save_state(state):
    BREAKER_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(BREAKER_FILE, "w") as f:
        json.dump(state, f)

def check():
    state = load_state()
    now = time.time()
    
    if state["breaker_until"] > now:
        print(f"Circuit breaker active until {state['breaker_until']}")
        return 1
    
    if state["failures"] >= FAILURE_THRESHOLD:
        # 探测恢复
        print("Circuit breaker attempting recovery probe")
        state["failures"] = 0
        save_state(state)
    
    return 0

def record_failure():
    state = load_state()
    state["failures"] += 1
    
    if state["failures"] >= FAILURE_THRESHOLD:
        state["breaker_until"] = time.time() + BREAKER_DURATION
        print(f"Circuit breaker triggered! Failures: {state['failures']}")
    
    save_state(state)

if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    elif "--failure" in sys.argv:
        record_failure()
    else:
        print("Usage: memos_circuit_breaker.py [--check|--failure]")
        sys.exit(1)
```

### openclaw.json完整配置示例

```json
{
  "contextPruning": {
    "enabled": true,
    "mode": "cache-ttl",
    "cacheTTL": 3600
  },
  "compaction": {
    "enabled": true,
    "keepTokens": 8000,
    "truncateAfterCompaction": true
  },
  "heartbeat": {
    "enabled": true,
    "intervalMinutes": 55
  },
  "memorySearch": {
    "enabled": true,
    "provider": "openai",
    "model": "BAAI/bge-m3",
    "baseURL": "https://api.siliconflow.cn/v1",
    "apiKey": "your-api-key-here"
  },
  "subagents": {
    "maxConcurrent": 12
  },
  "thinking": {
    "mode": "high"
  },
  "elevated": {
    "permissions": "full"
  },
  "blockStreaming": true
}
```

## 环境与前置条件

**必需组件**：
- OpenClaw Gateway（运行中）
- Python 3.7+（用于熔断器脚本）
- bash（用于防护脚本）
- curl和jq（用于API调用和JSON解析）

**可选组件**：
- SiliconFlow API Key（如果启用Memory Search）
- entity_extraction.py脚本（如果启用Auto-Dream）

**权限要求**：
- 能够读写 `~/openclaw/` 目录
- 能够终止和启动Gateway进程
- 能够修改AGENTS.md和openclaw.json配置文件

**操作系统**：
- Linux（测试环境为Ubuntu/Debian）
- macOS（需要调整部分命令，如`stat`语法）

## 配套文件

- `scripts/startup_memory_guard.sh` — 启动时强制检查熔断器状态和上下文使用率
- `scripts/safe_memory_search.sh` — 运行时防护包装器，在每次memory_search前自动检查
- `scripts/memos_circuit_breaker.py` — 熔断器状态管理脚本
- `six-agents-memory-guard-protocol.md` — 六代理共享协议文档

## Companion files

- `scripts/startup_memory_guard.sh` — automation script
- `scripts/safe_memory_search.sh` — automation script
- `scripts/deploy_memory_guard_to_all_agents.sh` — automation script

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.