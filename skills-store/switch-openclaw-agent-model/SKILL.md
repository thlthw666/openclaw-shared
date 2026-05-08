---
name: "switch-openclaw-agent-model"
description: "如何切换 OpenClaw 代理的默认模型配置。当用户提到「切换模型」「换回之前的模型」「为什么用的不是我设置的模型」「模型怎么变了」「想用 opus/sonnet/haiku」「修改代理模型」「更改默认模型」或任何涉及在 OpenClaw 系统中变更 AI 模型配置的场景时使用。包括临时切换（仅当前会话）和永久切换（修改配置文件）两种方式，以及配置热重载和会话模型绑定机制的说明。"
metadata: { "openclaw": { "emoji": "🔄" } }
---

# 切换 OpenClaw 代理的默认模型

帮助你在 OpenClaw 系统中切换代理使用的 AI 模型，支持临时切换和永久配置修改。

## 何时使用此技能
- 当前会话使用的模型不是你期望的模型
- 想要为特定代理永久更改默认模型（如从 sonnet 切换到 opus）
- 需要在不同模型之间快速切换以比较效果
- 发现代理"切回"了旧模型，想要固化新配置

## 步骤

### 1. 确认当前模型状态
首先明确当前使用的模型和代理：
```bash
# 当前模型信息通常显示在会话状态中
# 格式：模型名称（路由路径）
# 例如：claude-sonnet-4-6 (ccvibe/claude-sonnet-4-6)
```

**为什么重要**：确认起点才能正确切换，避免重复操作或配置错误的代理。

### 2. 选择切换方式

#### 方式 A：临时切换（仅当前会话）
```bash
/model ccvibe/claude-opus-4-6
```
- **适用场景**：快速测试、一次性任务
- **生效范围**：仅当前会话
- **优点**：即时生效，无需修改配置
- **缺点**：新会话仍使用原配置

#### 方式 B：永久切换（修改配置文件）
修改 `~/.openclaw/config/openclaw.json` 中对应代理的 `defaultModel` 字段。

**为什么选择永久切换**：如果你希望该代理的所有新会话都使用新模型，必须修改配置文件。

### 3. 执行永久配置修改

#### 3.1 备份原配置
```bash
cp ~/.openclaw/config/openclaw.json ~/.openclaw/config/openclaw.json.backup
```
**为什么备份**：配置文件是 JSON 格式，手动编辑可能引入语法错误，备份可快速回滚。

#### 3.2 修改配置文件
找到目标代理的配置块，修改 `defaultModel` 字段：
```json
{
  "agents": {
    "stock-analyst-agent": {
      "defaultModel": "ccvibe/claude-opus-4-6",  // 从 sonnet-4-6 改为 opus-4-6
      // ... 其他配置保持不变
    }
  }
}
```

**关键点**：
- 模型路径格式：`路由名称/模型名称`（如 `ccvibe/claude-opus-4-6`）
- 只修改 `defaultModel` 字段，不要改动其他配置
- 确保 JSON 语法正确（逗号、引号、括号匹配）

#### 3.3 热重载配置
向 Gateway 进程发送 HUP 信号：
```bash
# 查找 Gateway 进程 PID
ps aux | grep openclaw-gateway

# 发送 HUP 信号（假设 PID 为 12345）
kill -HUP 12345
```

**为什么用 HUP 信号**：OpenClaw Gateway 支持配置热重载，收到 HUP 信号后会重新读取配置文件，无需重启服务，避免中断现有会话。

### 4. 验证配置生效

#### 4.1 读取配置文件确认
```bash
cat ~/.openclaw/config/openclaw.json | grep -A 5 "stock-analyst-agent"
```
确认 `defaultModel` 字段已更新为目标模型。

#### 4.2 理解会话模型绑定机制
**重要**：已建立的会话会保持创建时的模型配置，不会因配置修改而改变。

- **当前会话**：仍使用旧模型（会话建立时的配置）
- **新会话**：自动使用新配置的模型

**验证方法**：发起新消息或新会话，检查模型是否为目标模型。

## 陷阱与解决方案

### ❌ 陷阱 1：修改配置后当前会话仍显示旧模型
**为什么失败**：会话在配置修改前已建立，模型配置在会话创建时绑定。

**✅ 正确做法**：
- 理解这是正常行为，不是配置失败
- 发起新会话验证配置是否生效
- 如需立即切换当前会话，使用 `/model` 命令临时切换

### ❌ 陷阱 2：修改配置文件后未热重载
**为什么失败**：Gateway 进程不会自动检测配置文件变化，必须显式通知。

**✅ 正确做法**：
- 修改配置后立即发送 HUP 信号
- 或重启 Gateway 服务（但会中断现有会话）

### ❌ 陷阱 3：模型路径格式错误
**为什么失败**：模型路径必须包含路由前缀，如 `ccvibe/claude-opus-4-6`，而不是 `claude-opus-4-6`。

**✅ 正确做法**：
- 使用完整路径：`路由名称/模型名称`
- 参考现有配置中的格式
- 确认路由名称在系统中已配置

### ❌ 陷阱 4：JSON 语法错误导致配置无效
**为什么失败**：手动编辑 JSON 容易遗漏逗号、引号或括号。

**✅ 正确做法**：
- 修改前备份配置文件
- 使用 JSON 验证工具检查语法：`jq . ~/.openclaw/config/openclaw.json`
- 如果出错，从备份恢复后重新修改

## 关键代码和配置

### 配置文件结构示例
```json
{
  "agents": {
    "stock-analyst-agent": {
      "name": "股票分析师",
      "defaultModel": "ccvibe/claude-opus-4-6",
      "systemPrompt": "...",
      "capabilities": ["股票技术分析", "基本面分析", "通达信指标编写"],
      "thinkingLevel": "high"
    }
  },
  "models": {
    "ccvibe/claude-opus-4-6": {
      "provider": "anthropic",
      "endpoint": "https://api.ccvibe.com/v1"
    },
    "ccvibe/claude-sonnet-4-6": {
      "provider": "anthropic",
      "endpoint": "https://api.ccvibe.com/v1"
    }
  }
}
```

### 热重载脚本
```bash
#!/bin/bash
# reload-openclaw-config.sh

CONFIG_FILE="$HOME/.openclaw/config/openclaw.json"
BACKUP_FILE="$CONFIG_FILE.backup"

# 验证 JSON 语法
if ! jq . "$CONFIG_FILE" > /dev/null 2>&1; then
    echo "❌ 配置文件 JSON 语法错误"
    exit 1
fi

# 查找 Gateway 进程
GATEWAY_PID=$(ps aux | grep openclaw-gateway | grep -v grep | awk '{print $2}')

if [ -z "$GATEWAY_PID" ]; then
    echo "❌ 未找到 Gateway 进程"
    exit 1
fi

# 发送 HUP 信号
kill -HUP "$GATEWAY_PID"
echo "✅ 配置已重载（PID: $GATEWAY_PID）"
```

### 验证当前模型的命令
```bash
# 方法 1：读取配置文件
jq '.agents["stock-analyst-agent"].defaultModel' ~/.openclaw/config/openclaw.json

# 方法 2：在会话中查看状态
# 会话状态通常包含当前模型信息
```

## 环境和前置条件

- **OpenClaw 版本**：支持配置热重载的版本（通常为 v1.0+）
- **配置文件路径**：`~/.openclaw/config/openclaw.json`
- **权限要求**：
  - 读写配置文件的权限
  - 向 Gateway 进程发送信号的权限（通常需要进程所有者或 root）
- **依赖工具**：
  - `jq`（用于 JSON 验证和解析，可选但推荐）
  - `ps`、`grep`、`kill`（查找进程和发送信号）

## 关键概念

### 会话模型绑定
OpenClaw 的会话在创建时绑定模型配置，后续配置修改不影响已建立的会话。这种设计保证了会话的一致性，避免中途切换模型导致上下文混乱。

### 配置热重载
Gateway 进程收到 HUP 信号后会重新读取配置文件，但不会中断现有会话。新会话会使用新配置，已建立的会话保持原配置。

### 模型路由
OpenClaw 使用路由机制管理多个模型提供商。模型路径格式为 `路由名称/模型名称`，路由配置在 `models` 字段中定义，包含 provider、endpoint 等信息。

## Companion files

- `scripts/reload-openclaw-config.sh` — automation script
- `references/openclaw-config-hot-reload.md` — reference documentation