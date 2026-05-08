---
name: "openclaw-memory-overload-protection-deployment"
description: "如何为OpenClaw代理部署记忆过载防护机制,解决assistant turn失败和上下文过载问题。当用户提到OpenClaw卡住、assistant turn失败、记忆插件导致超时、上下文爆满、需要熔断器保护、记忆注入过多、auto-recall失控、多次调用失败、需要启动检查、运行时防护、或任何涉及OpenClaw记忆系统稳定性的场景时使用。即使用户只是说'代理经常卡住'或'调用经常超时'而没有明确提到记忆系统,也应该考虑使用此技能排查是否是记忆过载导致。同时涵盖Memory Search语义搜索功能的启用和Auto-Dream自动记忆整理的配置。"
metadata: { "openclaw": { "emoji": "🛡️" } }
---

# OpenClaw记忆过载防护机制全面部署

为OpenClaw代理系统部署三层记忆防护机制,解决因记忆插件在上下文过载时仍然注入大量记忆导致的assistant turn失败问题,并启用Memory Search和Auto-Dream功能。

## 何时使用此技能

- OpenClaw代理频繁出现"assistant turn failed"错误
- 代理执行长时间无响应或卡住
- 怀疑记忆插件(memos-local-openclaw-plugin)导致上下文过载
- 需要为多个代理部署统一的记忆防护机制
- 需要启用Memory Search语义搜索功能
- 需要配置Auto-Dream自动记忆整理
- 代理在高负载场景下稳定性差

## 问题诊断

### 三层问题结构

**表层问题**:
- 命令执行超时(如speedtest-cli >30秒无输出)
- 进程卡住无响应

**中层问题**:
- "多次assistant turn失败"错误
- 模型调用超时
- 上下文过载

**深层问题**(核心):
- 防护规则已定义在`agent-runtime-rules.md`中
- 熔断器脚本`memos_circuit_breaker.py`已存在
- 但这些规则**从未被实际执行**
- 原因: AGENTS.md里的bash代码块只是"文档示例",OpenClaw不会自动执行
- Agent启动时没有主动运行这些检查
- `memos-local-openclaw-plugin`插件也没有实现熔断逻辑
- 导致`auto-recall`可能在上下文过载时仍然注入大量记忆

### 根本原因

**AGENTS.md里的bash代码块只是"文档",不是"可执行指令"**。这些代码需要:
1. 由Agent在每次启动时**主动调用**
2. 或集成到**OpenClaw插件内部**

但当前两者都没做到,导致防护规则形同虚设。

## 部署步骤

### 1. 创建启动时防护脚本

创建`scripts/startup_memory_guard.sh`:

```bash
#!/bin/bash
# OpenClaw Memory Guard - Startup Check
# 在每次会话启动时检查熔断器状态和上下文使用率

CIRCUIT_BREAKER_SCRIPT="$HOME/openclaw/scripts/memos_circuit_breaker.py"
CONTEXT_THRESHOLD=70

# 检查熔断器状态
if [ -f "$CIRCUIT_BREAKER_SCRIPT" ]; then
    BREAKER_STATUS=$(python3 "$CIRCUIT_BREAKER_SCRIPT" --check 2>/dev/null)
    if [ $? -ne 0 ]; then
        echo "⚠️ Memory circuit breaker is OPEN - disabling memory_search for this session"
        exit 1
    fi
fi

# 检查上下文使用率
CONTEXT_USAGE=$(openclaw context --usage 2>/dev/null | grep -oP '\d+(?=%)')
if [ -n "$CONTEXT_USAGE" ] && [ "$CONTEXT_USAGE" -gt "$CONTEXT_THRESHOLD" ]; then
    echo "⚠️ Context usage ${CONTEXT_USAGE}% exceeds threshold ${CONTEXT_THRESHOLD}% - disabling memory_search"
    exit 1
fi

echo "✅ Memory guard check passed - context: ${CONTEXT_USAGE}%"
exit 0
```

**为什么需要这个脚本**: 在会话启动时主动检查系统状态,如果上下文已经接近过载或熔断器已触发,提前禁用记忆搜索,避免雪上加霜。

设置可执行权限:
```bash
chmod +x scripts/startup_memory_guard.sh
```

### 2. 创建运行时防护包装器

创建`scripts/safe_memory_search.sh`:

```bash
#!/bin/bash
# OpenClaw Memory Guard - Runtime Wrapper
# 在每次调用memory_search前自动检查,超标时降级或跳过

QUERY="$1"
CIRCUIT_BREAKER_SCRIPT="$HOME/openclaw/scripts/memos_circuit_breaker.py"
CONTEXT_THRESHOLD=70

# 检查熔断器
if [ -f "$CIRCUIT_BREAKER_SCRIPT" ]; then
    python3 "$CIRCUIT_BREAKER_SCRIPT" --check >/dev/null 2>&1
    if [ $? -ne 0 ]; then
        echo "⚠️ Circuit breaker OPEN - skipping memory search"
        exit 0
    fi
fi

# 检查上下文
CONTEXT_USAGE=$(openclaw context --usage 2>/dev/null | grep -oP '\d+(?=%)')
if [ -n "$CONTEXT_USAGE" ] && [ "$CONTEXT_USAGE" -gt "$CONTEXT_THRESHOLD" ]; then
    echo "⚠️ Context ${CONTEXT_USAGE}% > ${CONTEXT_THRESHOLD}% - skipping memory search"
    exit 0
fi

# 执行实际搜索
openclaw memory search "$QUERY"
```

**为什么需要这个脚本**: 在每次记忆搜索前实时检查,如果系统已经过载,自动跳过搜索而不是强行执行导致崩溃。

设置可执行权限:
```bash
chmod +x scripts/safe_memory_search.sh
```

### 3. 更新AGENTS.md配置

在AGENTS.md的"Every Session"部分添加强制执行指令:

```markdown
## Every Session

在每次会话开始时,你必须:

1. **执行记忆防护检查** (强制):
   ```bash
   ~/openclaw/scripts/startup_memory_guard.sh
   ```
   - 如果检查失败(exit code != 0),本次会话禁用memory_search
   - 如果检查通过,正常使用记忆系统

2. **使用安全的记忆搜索** (推荐):
   - 不要直接调用 `memory_search`
   - 使用包装器: `~/openclaw/scripts/safe_memory_search.sh "查询内容"`
   - 包装器会自动检查并在必要时跳过搜索
```

**为什么这样修改**: 将防护检查从"文档示例"变成"强制执行指令",确保Agent在每次启动时真正运行这些检查。

### 4. 推广到多个代理

如果有多个代理(如六代理系统),需要同步防护机制:

```bash
# 定义代理列表
AGENTS=("trend-agent" "stock-analyst-agent" "writer-agent" "cognitive-agent" "tech-explorer-agent")

# 同步防护脚本
for agent in "${AGENTS[@]}"; do
    cp scripts/startup_memory_guard.sh "$HOME/openclaw/agents/$agent/scripts/"
    cp scripts/safe_memory_search.sh "$HOME/openclaw/agents/$agent/scripts/"
    chmod +x "$HOME/openclaw/agents/$agent/scripts/"*.sh
done

# 同步AGENTS.md配置
for agent in "${AGENTS[@]}"; do
    # 在每个代理的AGENTS.md中添加"Every Session"部分
    # (具体实现根据实际文件结构调整)
done
```

**为什么要推广**: 确保所有代理都受到同样的保护,避免某个代理因为缺少防护而成为系统的薄弱环节。

### 5. 创建共享协议文档

创建`six-agents-memory-guard-protocol.md`记录防护机制:

```markdown
# 六代理记忆防护共享协议

## 防护机制
1. **启动检查**: 每次会话开始前强制检查熔断器状态和上下文使用率
2. **运行时保护**: memory_search前自动检查,超标时降级或跳过
3. **熔断机制**: 连续3次失败→熔断10分钟→探测恢复

## 部署状态
- ✅ general-agent
- ✅ trend-agent
- ✅ stock-analyst-agent
- ✅ writer-agent
- ✅ cognitive-agent
- ✅ tech-explorer-agent

## 熔断器规则
- R-MEMOS-01: 连续3次记忆操作失败→触发熔断
- R-MEMOS-02: 熔断期间(10分钟)禁用auto-recall
- R-MEMOS-03: 熔断后每分钟探测一次,成功后恢复
```

### 6. 重启Gateway验证

```bash
# 终止旧进程
pkill -f "openclaw gateway"

# 启动新进程
openclaw gateway start

# 检查进程状态
ps aux | grep "openclaw gateway"
```

**为什么要重启**: 让新的配置和脚本生效,验证防护机制是否正常工作。

### 7. 启用Memory Search(可选)

如果需要语义搜索功能,在`openclaw.json`中启用:

```json
{
  "memorySearch": {
    "enabled": true,
    "provider": "openai",
    "model": "BAAI/bge-m3",
    "baseURL": "https://api.siliconflow.cn/v1",
    "apiKey": "your-api-key"
  }
}
```

**为什么启用**: Memory Search提供语义相似度搜索,比关键词匹配更智能,但会增加API调用成本。

测试Memory Search:
```bash
openclaw memory search "Dream 功能配置"
```

### 8. 配置Auto-Dream(可选)

在每个代理的`HEARTBEAT.md`中添加:

```markdown
## Auto-Dream v2

每次心跳检查时:
1. 读取 `~/.openclaw/last_dream_time`
2. 如果距上次执行 > 4小时:
   ```bash
   python3 ~/openclaw/scripts/entity_extraction.py --dream-cycle
   echo $(date +%s) > ~/.openclaw/last_dream_time
   ```
```

**为什么配置**: Auto-Dream定期整理记忆碎片,防止记忆库膨胀导致性能下降。

## 陷阱与解决方案

### ❌ 陷阱1: 防护规则写在AGENTS.md但从不执行

**为什么失败**: AGENTS.md里的bash代码块只是"文档示例",OpenClaw不会自动执行它们。

**✅ 正确做法**: 
- 在"Every Session"部分添加**强制执行指令**
- 明确告诉Agent"你必须执行这个脚本"
- 使用exit code判断是否禁用功能

### ❌ 陷阱2: 直接修改openclaw.json的agents配置

**为什么失败**: `agents.general-agent`这样的键名不被识别,会被`openclaw doctor --fix`清理掉。

**✅ 正确做法**:
- 检查OpenClaw文档确认正确的配置键名
- 或者在AGENTS.md和HEARTBEAT.md中配置,不依赖openclaw.json

### ❌ 陷阱3: 假设Gateway重启后立即可用

**为什么失败**: Gateway重启后需要2-5分钟初始化(加载配置、连接模型、初始化插件)。

**✅ 正确做法**:
- 重启后等待3-5分钟再发送消息
- 检查Gateway日志确认初始化完成
- 不要把初始化延迟误判为"卡住"

### ❌ 陷阱4: 只在一个代理部署防护机制

**为什么失败**: 其他代理仍然可能因为记忆过载而失败,成为系统的薄弱环节。

**✅ 正确做法**:
- 创建共享协议文档
- 同步防护脚本到所有代理
- 统一更新所有代理的AGENTS.md

### ❌ 陷阱5: 启用Memory Search后不测试

**为什么失败**: 配置可能有误(API key错误、模型不可用等),但不测试就不知道。

**✅ 正确做法**:
- 启用后立即执行一次真实搜索
- 检查是否返回结果
- 查看日志确认API调用成功

## 关键代码和配置

### 熔断器脚本(已存在)

`memos_circuit_breaker.py`应该已经存在于`~/openclaw/scripts/`中,实现R-MEMOS-01/02/03规则:

```python
#!/usr/bin/env python3
# 熔断器逻辑:
# - 连续3次失败 → 熔断10分钟
# - 熔断期间禁用auto-recall
# - 每分钟探测一次,成功后恢复
```

### Memory Search配置

完整的`openclaw.json`配置示例:

```json
{
  "memorySearch": {
    "enabled": true,
    "provider": "openai",
    "model": "BAAI/bge-m3",
    "baseURL": "https://api.siliconflow.cn/v1",
    "apiKey": "sk-your-api-key",
    "dimensions": 1024,
    "maxResults": 10
  },
  "agents": {
    "defaults": {
      "contextPruning": {
        "mode": "cache-ttl",
        "ttl": 3600
      },
      "compaction": {
        "keepTokens": 8000,
        "truncateAfterCompaction": true
      }
    }
  }
}
```

### AGENTS.md完整示例

```markdown
# General Agent

## Every Session

在每次会话开始时,你必须:

1. **执行记忆防护检查** (强制):
   ```bash
   ~/openclaw/scripts/startup_memory_guard.sh
   ```
   - 如果检查失败(exit code != 0),本次会话禁用memory_search
   - 如果检查通过,正常使用记忆系统

2. **使用安全的记忆搜索** (推荐):
   - 不要直接调用 `memory_search`
   - 使用包装器: `~/openclaw/scripts/safe_memory_search.sh "查询内容"`

## 记忆系统熔断器

当前状态由 `memos_circuit_breaker.py` 管理:
- R-MEMOS-01: 连续3次失败→熔断
- R-MEMOS-02: 熔断10分钟
- R-MEMOS-03: 探测恢复

启动检查会自动处理熔断状态,无需手动干预。
```

## 环境和前置条件

**必需**:
- OpenClaw Gateway运行中
- Python 3.x(用于熔断器脚本)
- bash shell(用于防护脚本)
- `memos-local-openclaw-plugin`插件已安装

**可选**:
- Memory Search需要embedding API(如SiliconFlow)
- Auto-Dream需要`entity_extraction.py`脚本

**权限**:
- 脚本需要可执行权限(`chmod +x`)
- 需要读写`~/.openclaw/`目录的权限

**版本**:
- OpenClaw: 测试于2026年5月版本
- Python: 3.8+

## 验证方法

### 验证防护机制已生效

1. 检查启动日志:
```bash
tail -f /tmp/openclaw-gateway.log | grep "Memory guard"
```

应该看到类似输出:
```
✅ Memory guard check passed - context: 31%
```

2. 检查熔断器状态:
```bash
python3 ~/openclaw/scripts/memos_circuit_breaker.py --check
echo $?  # 应该返回0(正常)或1(熔断中)
```

3. 检查上下文使用率:
```bash
openclaw context --usage
```

### 验证Memory Search

```bash
openclaw memory search "测试查询"
```

应该返回相关记忆片段,而不是错误信息。

### 验证Auto-Dream

检查最后执行时间:
```bash
cat ~/.openclaw/last_dream_time
date -d @$(cat ~/.openclaw/last_dream_time)
```

## 伴随文件

- `scripts/startup_memory_guard.sh` — 启动时检查熔断器状态和上下文使用率,失败时禁用memory_search
- `scripts/safe_memory_search.sh` — 运行时包装器,在每次记忆搜索前自动检查并在必要时跳过
- `scripts/memos_circuit_breaker.py` — 熔断器核心逻辑,实现R-MEMOS-01/02/03规则(应该已存在)
- `six-agents-memory-guard-protocol.md` — 六代理共享协议文档,记录防护机制的部署状态和规则