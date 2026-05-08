# OpenClaw Gateway OOM 诊断参考手册

## 系统日志和诊断命令

### 1. 进程内存检查

```bash
# 查看 Gateway 进程内存占用
ps aux | grep openclaw-gateway

# 持续监控内存变化
watch -n 10 'ps aux | grep openclaw-gateway'
```

**关键指标解读**：
- RSS (Resident Set Size)：实际物理内存占用
- 正常范围：500MB - 1GB
- 危险阈值：> 1.5GB
- 临界状态：> 1.8GB（即将触发 OOM Killer）

### 2. OOM Killer 日志分析

```bash
# 查看最近的 OOM 事件
dmesg | grep -i "killed process" | tail -20

# 查看完整的 OOM 详情
dmesg | grep -i "out of memory" -A 20
```

**日志解读示例**：
```
[12345.678] Out of memory: Killed process 1234 (openclaw-gatewa) total-vm:2048000kB, anon-rss:1638400kB, file-rss:0kB
```
- `total-vm`：虚拟内存总量
- `anon-rss`：匿名常驻内存（实际占用）
- `file-rss`：文件映射内存

### 3. 内存累积模式识别

```bash
# 检查最近的大文件操作
find ~/.openclaw -name "*.pdf" -o -name "*.html" -mtime -1 -exec ls -lh {} \;

# 检查记忆系统注入频率
grep -r "auto-recall" ~/.openclaw/logs/ | tail -50

# 统计上下文大小（如果有日志）
grep -r "context_tokens" ~/.openclaw/logs/ | tail -20
```

## 熔断器系统

### 熔断器状态检查

```bash
# 检查当前状态
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py check
```

**输出解读**：
```
Circuit Breaker Status: closed
Success count: 0
Failure count: 0
```

- `closed`：正常工作
- `open`：已熔断，拒绝所有请求
- `half_open`：尝试恢复中
- 成功/失败都是 0：**熔断器从未被调用**（警告信号）

### 熔断器操作命令

```bash
# 清空过期记忆（inbox）
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py clear-inbox

# 手动触发熔断（紧急情况）
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py trip

# 重置熔断器
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py reset
```

### 熔断器配置文件

位置：`~/.openclaw/shared-memory/config.json`

```json
{
  "circuit_breaker": {
    "failure_threshold": 3,
    "timeout_seconds": 600,
    "half_open_requests": 1
  }
}
```

**参数说明**：
- `failure_threshold`：连续失败多少次后熔断
- `timeout_seconds`：熔断持续时间（秒）
- `half_open_requests`：半开状态下允许的测试请求数

## 内存监控脚本

### 自动监控和重启脚本

保存为：`~/.openclaw/scripts/monitor_gateway_memory.sh`

```bash
#!/bin/bash
# OpenClaw Gateway 内存监控脚本

THRESHOLD_MB=1500
GATEWAY_PID=$(pgrep -f openclaw-gateway)

if [ -z "$GATEWAY_PID" ]; then
    echo "[$(date)] Gateway not running" >&2
    exit 1
fi

RSS_KB=$(ps -p $GATEWAY_PID -o rss= | tr -d ' ')
RSS_MB=$((RSS_KB / 1024))

echo "[$(date)] Gateway memory: ${RSS_MB}MB"

if [ $RSS_MB -gt $THRESHOLD_MB ]; then
    echo "[$(date)] ⚠️  Memory exceeded ${THRESHOLD_MB}MB, restarting..." >&2
    systemctl restart openclaw.service
    echo "[$(date)] Gateway restarted"
fi
```

**部署步骤**：

```bash
# 1. 创建脚本目录
mkdir -p ~/.openclaw/scripts

# 2. 保存脚本并添加执行权限
chmod +x ~/.openclaw/scripts/monitor_gateway_memory.sh

# 3. 测试运行
~/.openclaw/scripts/monitor_gateway_memory.sh

# 4. 添加到 crontab（每小时检查一次）
crontab -e
# 添加这一行：
0 * * * * ~/.openclaw/scripts/monitor_gateway_memory.sh >> ~/.openclaw/logs/memory-monitor.log 2>&1
```

### 定时重启配置

```bash
# 编辑 crontab
crontab -e

# 添加每天凌晨 4 点重启
0 4 * * * systemctl restart openclaw.service

# 或者每 12 小时重启一次
0 */12 * * * systemctl restart openclaw.service
```

## 内存累积的常见原因

### 1. 大文件处理

**触发场景**：
- 读取大型 PDF 文档（> 10MB）
- 抓取长篇 HTML 文章
- 处理大型日志文件

**内存影响**：
- 单个 PDF 可能占用 50-200MB 上下文
- HTML 文章通常 10-50MB
- 内容会保留在整个对话期间

### 2. 记忆系统持续注入

**触发场景**：
- `auto-recall` 插件在每轮对话前注入历史记忆
- 长对话中累积注入 10+ 条记忆
- 每条记忆可能包含大量上下文

**内存影响**：
- 每条记忆 5-20KB
- 10 条记忆 = 50-200KB
- 在长对话中持续累积

### 3. 长对话上下文膨胀

**触发场景**：
- 多轮代码生成和调试
- 保留所有中间结果和错误日志
- 上下文从未压缩或清理

**内存影响**：
- 每轮对话增加 10-50KB
- 20 轮对话 = 200KB - 1MB
- 叠加大文件和记忆注入后指数增长

### 4. 叠加效应

**最危险的组合**：
```
大文件 (100MB) + 记忆注入 (200KB) + 长对话 (500KB) + 代码调试 (300KB)
= 总上下文 > 100MB
→ Gateway 进程内存 > 1.5GB
→ 触发 OOM Killer
```

## 紧急恢复流程

### 场景 1：Gateway 无响应

```bash
# 1. 检查进程是否存在
ps aux | grep openclaw-gateway

# 2. 如果进程存在但无响应，强制重启
sudo systemctl restart openclaw.service

# 3. 等待 30 秒
sleep 30

# 4. 验证恢复
ps aux | grep openclaw-gateway
```

### 场景 2：反复崩溃

```bash
# 1. 立即重启
sudo systemctl restart openclaw.service

# 2. 清空记忆 inbox
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py clear-inbox

# 3. 手动触发熔断（暂停记忆注入 10 分钟）
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py trip

# 4. 建议用户发送 /new 开启新会话
```

### 场景 3：内存泄漏怀疑

```bash
# 1. 记录当前内存
ps aux | grep openclaw-gateway > /tmp/mem_before.txt

# 2. 重启 Gateway
sudo systemctl restart openclaw.service

# 3. 等待 5 分钟
sleep 300

# 4. 再次记录内存
ps aux | grep openclaw-gateway > /tmp/mem_after.txt

# 5. 对比差异
diff /tmp/mem_before.txt /tmp/mem_after.txt
```

如果重启后内存立即回到 500MB 以下，说明是**上下文累积**而非内存泄漏。

## AGENTS.md 中的熔断规则

### R-MEMOS-01：熔断器规则

```
当记忆系统连续失败 3 次时：
1. 自动进入熔断状态
2. 停止所有记忆注入 10 分钟
3. 10 分钟后尝试恢复（half-open）
4. 如果恢复成功，重置计数器
5. 如果再次失败，继续熔断
```

### R-MEMOS-02：上下文压缩规则

```
根据上下文使用率动态调整记忆注入：
- 上下文 < 70%：正常注入（最多 5 条记忆）
- 上下文 70-85%：只注入最近 2 条记忆
- 上下文 > 85%：完全跳过记忆注入
```

**注意**：这些规则需要 OpenClaw 官方支持，目前可能未实现。

## 故障排查决策树

```
用户报告 "Something went wrong"
│
├─ 检查 Gateway 进程内存
│  ├─ > 1.5GB → 内存耗尽（OOM）
│  │  └─ 立即重启 + 清空 inbox + 触发熔断
│  │
│  └─ < 1GB → 检查其他原因
│     ├─ 检查 dmesg 日志
│     ├─ 检查模型 API 状态
│     └─ 检查网络连接
│
├─ 检查 OOM Killer 日志
│  ├─ 有 openclaw-gatewa 被杀记录 → 确认 OOM
│  └─ 无记录 → 检查其他原因
│
└─ 检查熔断器状态
   ├─ 成功/失败都是 0 → 熔断器未被调用（警告）
   └─ 失败 > 3 → 记忆系统故障
```

## 性能基准

### 正常运行状态

- Gateway 进程内存：500MB - 1GB
- 上下文使用率：< 70%
- 记忆注入延迟：< 2 秒
- 响应时间：< 5 秒

### 警告状态

- Gateway 进程内存：1GB - 1.5GB
- 上下文使用率：70% - 85%
- 记忆注入延迟：2 - 5 秒
- 响应时间：5 - 10 秒

### 危险状态

- Gateway 进程内存：> 1.5GB
- 上下文使用率：> 85%
- 记忆注入延迟：> 5 秒
- 响应时间：> 10 秒或超时

**建议**：在警告状态时主动重启或开启新会话，避免进入危险状态。