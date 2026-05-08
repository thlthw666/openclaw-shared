---
name: "diagnose-oom-memory-exhaustion-gateway"
description: "如何诊断和解决 OpenClaw Gateway 因内存耗尽(OOM)导致的反复崩溃问题。当你遇到'Something went wrong'错误、Gateway 进程频繁重启、系统响应缓慢、长对话后突然失败、或者用户报告'今天已经多次修复'等问题时使用。适用于内存泄漏排查、OOM Killer 日志分析、上下文累积诊断、记忆系统熔断、Gateway 进程监控等场景。即使用户没有明确说'内存'或'OOM',只要描述了反复失败、越用越慢、突然中断等现象,都应该考虑使用这个技能进行系统性诊断。"
metadata: { "openclaw": { "emoji": "🔴" } }
---

# 诊断和解决 Gateway 内存耗尽(OOM)问题

当 OpenClaw Gateway 因内存耗尽反复崩溃时,系统性诊断根本原因并实施长期解决方案。

## 何时使用这个技能

- 用户报告"Something went wrong"错误反复出现
- Gateway 进程频繁重启或无响应
- 长对话进行到一半突然失败
- 用户说"今天已经多次修复"但问题仍然复现
- 系统在处理大文件(PDF、HTML)或长上下文后变慢
- 记忆系统持续注入导致上下文膨胀
- 需要排查是模型、配置还是插件导致的问题

## 诊断步骤

### 1. 检查 Gateway 进程内存使用

首先确认 Gateway 进程的实际内存占用:

```bash
ps aux | grep openclaw-gateway
```

**为什么这样做**: 直接查看进程的 RSS(常驻内存)占用,如果超过 1.5GB 就是危险信号。正常情况下 Gateway 应该在 500MB-1GB 之间。

### 2. 查看系统 OOM Killer 日志

检查系统是否因内存不足杀死了进程:

```bash
dmesg | grep -i "killed process" | tail -20
```

**为什么这样做**: Linux 的 OOM Killer 会在内存耗尽时强制杀死占用最多内存的进程。日志会显示被杀进程的名称、PID 和内存占用(RSS)。如果看到 `openclaw-gatewa` 被杀,就确认了 OOM 问题。

### 3. 分析内存累积的原因

检查最近的对话历史,识别内存累积的模式:

```bash
# 检查最近的大文件操作
find ~/.openclaw -name "*.pdf" -o -name "*.html" -mtime -1 -exec ls -lh {} \;

# 检查记忆系统的注入频率
grep -r "auto-recall" ~/.openclaw/logs/ | tail -50
```

**为什么这样做**: 内存累积通常由以下因素叠加:
- 大文件内容(PDF、HTML)加载到上下文
- 记忆系统持续注入历史记忆
- 长对话的上下文不断增长
- 多轮代码生成和调试保留所有中间结果

### 4. 检查熔断器状态

验证记忆系统的熔断机制是否正常工作:

```bash
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py check
```

**为什么这样做**: 熔断器应该在记忆系统失败次数过多时自动停止注入,防止雪崩。如果成功/失败次数都是 0,说明熔断器从未被调用,记忆系统可能在绕过保护机制。

## 问题表现和解决方案

### ❌ 问题: Gateway 进程占用 1.6GB+ 内存

**原因**: 长对话 + 大文件 + 记忆持续注入导致上下文膨胀

**✅ 立即解决**:
```bash
systemctl restart openclaw.service
```

**效果**: 清空内存,重置上下文,30秒后恢复正常

### ❌ 问题: 熔断器从未触发(成功/失败都是 0)

**原因**: `auto-recall` 插件不遵守 `AGENTS.md` 中定义的熔断规则

**✅ 手动触发熔断**:
```bash
# 清空 inbox(过期记忆)
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py clear-inbox

# 如果需要强制熔断
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py trip
```

**效果**: 暂停记忆注入 10 分钟,给系统喘息时间

### ❌ 问题: 用户报告"今天已经多次修复"

**原因**: 只重启 Gateway 是治标不治本,没有解决根本的内存累积问题

**✅ 长期解决方案**:

1. **添加定时重启**(防止累积):
```bash
# 编辑 crontab
crontab -e

# 添加每天凌晨 4 点重启
0 4 * * * systemctl restart openclaw.service
```

2. **启用上下文压缩**(如果支持):
检查 `AGENTS.md` 中的 Hermes 规则是否生效:
- 上下文 >70%: 只注入最近 2 条记忆
- 上下文 >85%: 完全跳过记忆注入

3. **监控内存使用**:
创建监控脚本,在内存超过阈值时自动告警或限制记忆注入。

## 关键代码和配置

### 内存监控脚本

```bash
#!/bin/bash
# 保存为 ~/.openclaw/scripts/monitor_gateway_memory.sh

THRESHOLD_MB=1500
GATEWAY_PID=$(pgrep -f openclaw-gateway)

if [ -z "$GATEWAY_PID" ]; then
    echo "Gateway not running"
    exit 1
fi

RSS_KB=$(ps -p $GATEWAY_PID -o rss= | tr -d ' ')
RSS_MB=$((RSS_KB / 1024))

echo "Gateway memory: ${RSS_MB}MB"

if [ $RSS_MB -gt $THRESHOLD_MB ]; then
    echo "⚠️  Memory exceeded ${THRESHOLD_MB}MB, restarting..."
    systemctl restart openclaw.service
fi
```

**使用方法**:
```bash
chmod +x ~/.openclaw/scripts/monitor_gateway_memory.sh

# 添加到 crontab,每小时检查一次
0 * * * * ~/.openclaw/scripts/monitor_gateway_memory.sh >> ~/.openclaw/logs/memory-monitor.log 2>&1
```

### 记忆系统熔断器配置

如果需要手动配置熔断阈值,编辑 `~/.openclaw/shared-memory/config.json`:

```json
{
  "circuit_breaker": {
    "failure_threshold": 3,
    "timeout_seconds": 600,
    "half_open_requests": 1
  }
}
```

## 环境和前置条件

- **操作系统**: Linux(测试于 Ubuntu/Debian)
- **OpenClaw 版本**: 需要支持 `systemctl` 管理的版本
- **Python 版本**: 3.6+ (用于熔断器脚本)
- **权限要求**: 
  - 需要 `sudo` 权限执行 `systemctl restart`
  - 需要读取 `/var/log/syslog` 或 `dmesg` 的权限
- **依赖工具**: `ps`, `grep`, `dmesg`, `systemctl`

## 验证和测试

### 验证 OOM 问题已解决

1. **重启后检查内存**:
```bash
# 等待 30 秒让 Gateway 完全启动
sleep 30
ps aux | grep openclaw-gateway
```
预期: RSS 应该在 500MB 以下

2. **测试长对话**:
进行一次包含大文件读取的长对话,观察内存增长:
```bash
watch -n 10 'ps aux | grep openclaw-gateway'
```

3. **检查 OOM Killer 日志**:
```bash
dmesg | grep -i "killed process" | tail -5
```
预期: 没有新的 `openclaw-gatewa` 被杀记录

### 验证熔断器工作

```bash
# 触发多次记忆失败(模拟)
for i in {1..5}; do
    python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py fail
done

# 检查状态
python3 ~/.openclaw/shared-memory/scripts/memos_circuit_breaker.py check
```
预期: 状态变为 `open`,失败次数 ≥3

## 常见陷阱和解决方案

### ❌ 陷阱: 只看错误信息,不看系统日志

**为什么会失败**: "Something went wrong" 是通用错误,可能是网络、模型、内存等多种原因。不看 `dmesg` 就无法确认是 OOM。

**✅ 正确做法**: 
1. 先看 `dmesg | grep -i oom`
2. 再看 `ps aux` 确认内存占用
3. 最后看应用日志

### ❌ 陷阱: 频繁重启 Gateway 但不解决根本原因

**为什么会失败**: 重启只是清空内存,如果不限制记忆注入或添加定时重启,几小时后又会 OOM。

**✅ 正确做法**:
- 重启是应急措施
- 必须配合定时重启或熔断器
- 监控内存趋势,找到累积的根源

### ❌ 陷阱: 假设熔断器会自动工作

**为什么会失败**: `AGENTS.md` 中的规则只是文档,`auto-recall` 插件可能没有实现这些规则。

**✅ 正确做法**:
- 手动检查熔断器状态
- 如果从未触发,说明插件没有调用熔断器
- 需要手动触发或向 OpenClaw 官方反馈

### ❌ 陷阱: 在生产环境直接测试大文件处理

**为什么会失败**: 大文件(如 100MB 的 PDF)会瞬间占用大量内存,可能直接触发 OOM。

**✅ 正确做法**:
- 先在测试环境验证
- 使用小文件(< 10MB)测试
- 逐步增加文件大小,观察内存增长曲线

## 记录和复盘

### 问题记录模板

每次遇到 OOM 问题时,记录到 `MEMORY.md`:

```markdown
## OOM 问题记录 - YYYY-MM-DD

### 触发场景
- 对话轮数: X 轮
- 大文件操作: 是/否(文件大小)
- 记忆注入次数: X 次
- Gateway 内存峰值: X MB

### 诊断结果
- OOM Killer 日志: [粘贴关键日志]
- 熔断器状态: open/closed/half-open
- 根本原因: [简述]

### 解决方案
- 立即措施: [重启/熔断/清理]
- 长期措施: [定时重启/监控/优化]

### 预防措施
- [ ] 添加定时重启
- [ ] 配置内存监控
- [ ] 优化记忆注入策略
```

### 向 OpenClaw 官方反馈

如果确认是 `auto-recall` 插件的问题,提供以下信息:

1. **复现步骤**: 长对话 + 大文件 + 记忆注入
2. **系统信息**: `uname -a`, Gateway 版本
3. **日志**: `dmesg` OOM 日志, `ps aux` 内存快照
4. **期望行为**: 熔断器应该在上下文 >70% 时限制记忆注入

## 相关技能

- **系统监控**: 如何设置 Prometheus/Grafana 监控 Gateway 内存
- **日志分析**: 如何从 OpenClaw 日志中提取性能指标
- **上下文优化**: 如何在不损失功能的前提下压缩上下文

## Companion files

- `scripts/monitor_gateway_memory.sh` — automation script
- `scripts/diagnose_oom.sh` — automation script
- `references/oom-diagnosis-reference.md` — reference documentation