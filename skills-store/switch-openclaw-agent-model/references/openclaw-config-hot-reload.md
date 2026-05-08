# OpenClaw 配置热重载机制

## 核心机制

OpenClaw Gateway 支持通过 SIGHUP 信号进行配置热重载，无需重启服务即可应用新配置。

## 信号处理

### HUP 信号（热重载）
```bash
# 查找 Gateway 进程
ps aux | grep openclaw-gateway | grep -v grep

# 发送 HUP 信号
kill -HUP <PID>
```

**行为**：
- Gateway 进程收到 HUP 信号后重新读取 `~/.openclaw/config/openclaw.json`
- 已建立的会话不受影响（继续使用旧配置）
- 新建立的会话自动使用新配置
- 不会中断服务或断开现有连接

## 会话模型绑定机制

**关键特性**：会话在创建时绑定模型配置，配置修改不影响已存在的会话。

### 时间线示例
```
时刻 T0: 配置文件中 defaultModel = "sonnet-4-6"
时刻 T1: 用户建立会话 A（绑定 sonnet-4-6）
时刻 T2: 修改配置 defaultModel = "opus-4-6"
时刻 T3: 发送 HUP 信号（Gateway 重载配置）
时刻 T4: 会话 A 继续使用 sonnet-4-6（不变）
时刻 T5: 用户建立会话 B（绑定 opus-4-6）
```

### 验证配置生效的正确方法

❌ **错误**：在当前会话中检查模型是否变化
- 当前会话模型不会改变
- 会误以为配置未生效

✅ **正确**：
1. 读取配置文件确认修改已保存
   ```bash
   jq '.agents["agent-name"].defaultModel' ~/.openclaw/config/openclaw.json
   ```
2. 确认 HUP 信号已发送且进程未报错
3. 发起新会话或新消息，检查新会话的模型配置

## 配置文件验证

### JSON 语法检查
```bash
# 使用 jq 验证 JSON 语法
jq . ~/.openclaw/config/openclaw.json > /dev/null

# 如果有语法错误，jq 会输出错误信息
# 如果成功，无输出（退出码 0）
```

### 自动化热重载脚本
```bash
#!/bin/bash
# reload-openclaw-config.sh

CONFIG_FILE="$HOME/.openclaw/config/openclaw.json"

# 1. 验证 JSON 语法
if ! jq . "$CONFIG_FILE" > /dev/null 2>&1; then
    echo "❌ 配置文件 JSON 语法错误"
    jq . "$CONFIG_FILE"  # 显示错误详情
    exit 1
fi

# 2. 查找 Gateway 进程
GATEWAY_PID=$(ps aux | grep openclaw-gateway | grep -v grep | awk '{print $2}')

if [ -z "$GATEWAY_PID" ]; then
    echo "❌ 未找到 openclaw-gateway 进程"
    exit 1
fi

# 3. 发送 HUP 信号
if kill -HUP "$GATEWAY_PID"; then
    echo "✅ 配置已重载（PID: $GATEWAY_PID）"
    echo "提示：已存在的会话仍使用旧配置，新会话将使用新配置"
else
    echo "❌ 发送信号失败（权限不足？）"
    exit 1
fi
```

## 常见问题

### Q: 为什么修改配置后当前会话模型没变？
A: 这是正常行为。会话在创建时绑定模型配置，不会因配置修改而改变。新会话会使用新配置。

### Q: 如何确认热重载成功？
A: 
1. 检查 Gateway 进程日志（如果有）
2. 读取配置文件确认修改已保存
3. 发起新会话验证模型配置

### Q: 热重载会影响正在进行的任务吗？
A: 不会。已建立的会话和正在执行的任务不受影响，只有新会话会使用新配置。

### Q: 如果配置文件有语法错误会怎样？
A: Gateway 会拒绝重载配置，继续使用旧配置。建议修改前备份，修改后用 `jq` 验证语法。

## 最佳实践

1. **修改前备份**
   ```bash
   cp ~/.openclaw/config/openclaw.json ~/.openclaw/config/openclaw.json.backup
   ```

2. **修改后验证语法**
   ```bash
   jq . ~/.openclaw/config/openclaw.json
   ```

3. **使用脚本自动化**
   - 集成语法检查、信号发送、验证步骤
   - 减少人为错误

4. **理解会话绑定机制**
   - 不要期望当前会话立即改变
   - 通过新会话验证配置

5. **记录配置变更**
   - 在配置文件中添加注释（如果格式支持）
   - 或维护单独的变更日志
