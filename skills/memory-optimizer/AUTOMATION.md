# SimplerMem自动化配置文档

## ✅ 已配置的自动化

### 1. Heartbeat集成（主方案）

**位置**: `HEARTBEAT.md` → Section 4

**触发机制**: 每次heartbeat检查时运行 `auto_optimize.py`

**频率**: 自动限频，每20小时运行一次

**流程**:
```
Heartbeat触发 
  → auto_optimize.py检查上次运行时间
  → 如果>20小时，运行optimize.py
  → 生成.optimized.md文件
  → 更新optimization_state.json
```

**优点**:
- ✅ 完全自动，无需人工干预
- ✅ 智能限频，避免重复运行
- ✅ 状态追踪，可查看历史记录

---

### 2. 状态追踪

**状态文件**: `memory/optimization_state.json`

**内容示例**:
```json
{
  "last_run": "2026-02-13T11:40:11",
  "total_runs": 1,
  "last_result": {
    "success": true,
    "message": "✅ 记忆已优化，请审核: memory/2026-02-13.optimized.md",
    "file": "/home/node/.openclaw/workspace/memory/2026-02-13.optimized.md"
  }
}
```

**查看状态**:
```bash
cat memory/optimization_state.json | jq
```

---

## 📋 手动操作指南

### 审核优化结果

当自动化运行后，会生成 `.optimized.md` 文件：

```bash
# 查看优化结果
cat memory/2026-02-13.optimized.md

# 对比原文件
diff -u memory/2026-02-13.md memory/2026-02-13.optimized.md

# 确认无误后应用
mv memory/2026-02-13.optimized.md memory/2026-02-13.md

# 提交到Git
git add memory/2026-02-13.md
git commit -m "应用SimplerMem优化"
```

### 强制运行优化

```bash
# 删除状态文件强制运行
rm memory/optimization_state.json

# 运行自动化脚本
python3 skills/memory-optimizer/auto_optimize.py
```

### 查看优化历史

```bash
# 查看状态文件
cat memory/optimization_state.json

# 查看所有.optimized文件
ls -lh memory/*.optimized.md
```

---

## 🔧 可选方案：Cron定时任务

如果希望在固定时间运行（例如每天凌晨3点），可以添加Cron任务：

### 创建Cron任务

```bash
# 列出现有任务
cron list

# 添加SimplerMem优化任务
cron add \
  --name "SimplerMem每日优化" \
  --schedule '{"kind":"cron","expr":"0 3 * * *","tz":"UTC"}' \
  --payload '{"kind":"systemEvent","text":"运行SimplerMem记忆优化"}' \
  --session-target main
```

**Cron表达式说明**:
- `0 3 * * *` = 每天凌晨3点（UTC）
- `0 */6 * * *` = 每6小时
- `0 0 * * 0` = 每周日凌晨

### 查看Cron任务

```bash
cron list
```

### 删除Cron任务

```bash
cron remove --job-id <任务ID>
```

---

## 📊 性能监控

### 优化效果统计

```bash
# 分析原始文件
python3 skills/memory-optimizer/analyze.py --date 2026-02-13

# 对比优化前后
echo "原始文件:"
wc -w memory/2026-02-13.md
echo "优化后:"
wc -w memory/2026-02-13.optimized.md
```

### 批量统计

```bash
# 统计所有优化文件的压缩率
for file in memory/*.optimized.md; do
  base=$(basename "$file" .optimized.md)
  orig="memory/$base.md"
  if [ -f "$orig" ]; then
    orig_size=$(wc -c < "$orig")
    opt_size=$(wc -c < "$file")
    ratio=$(echo "scale=2; (1 - $opt_size / $orig_size) * 100" | bc)
    echo "$base: ${ratio}% compression"
  fi
done
```

---

## ⚙️ 配置参数

### auto_optimize.py 配置

编辑 `skills/memory-optimizer/auto_optimize.py`：

```python
# 检查间隔（小时）
CHECK_INTERVAL_HOURS = 20

# 自动应用阈值（密度分数）
AUTO_APPLY_THRESHOLD = 0.70

# 超时时间（秒）
OPTIMIZATION_TIMEOUT = 360
```

### optimize.py 配置

```bash
# 调整密度阈值
python3 optimize.py --threshold 0.5  # 更严格
python3 optimize.py --threshold 0.25 # 更宽松

# 批量处理
python3 optimize.py --batch --days 7
```

---

## 🛡️ 故障排除

### 问题1: 自动化未运行

**检查**:
```bash
# 查看状态
cat memory/optimization_state.json

# 手动运行测试
python3 skills/memory-optimizer/auto_optimize.py
```

**解决**:
- 删除状态文件重置: `rm memory/optimization_state.json`
- 检查脚本权限: `chmod +x skills/memory-optimizer/*.py`

### 问题2: 优化失败

**检查日志**:
```bash
# 查看错误信息
cat memory/optimization_state.json | jq .last_result.message
```

**手动测试**:
```bash
# 直接运行优化脚本
python3 skills/memory-optimizer/optimize.py --date 2026-02-13
```

### 问题3: .optimized.md累积过多

**清理旧文件**:
```bash
# 删除7天前的.optimized文件
find memory -name "*.optimized.md" -mtime +7 -delete

# 或者全部清理
rm memory/*.optimized.md
```

---

## 📈 未来增强

### 计划中的功能

1. **自动应用** - 密度>0.7自动替换原文件
2. **质量报告** - 每周发送优化统计
3. **语义合并** - Stage B.2合并相似记忆
4. **混合检索** - Stage C智能检索集成

### 实验性功能

```bash
# 启用自动应用（需谨慎）
export SIMPERMEM_AUTO_APPLY=true
python3 auto_optimize.py
```

---

**当前版本**: v1.0.0  
**状态**: ✅ 生产就绪  
**自动化**: ✅ 已启用（Heartbeat）  
**最后更新**: 2026-02-13
