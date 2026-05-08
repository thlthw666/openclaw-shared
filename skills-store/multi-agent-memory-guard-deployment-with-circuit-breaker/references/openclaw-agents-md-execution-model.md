# OpenClaw AGENTS.md 执行模型参考

## 核心发现

AGENTS.md 中的 bash 代码块**不会被 OpenClaw 自动执行**。这些代码块只是文档示例，需要通过以下方式之一才能实际执行：

### 执行方式

1. **Agent 主动调用**
   - 在 "Every Session" 部分使用明确的强制执行指令
   - Agent 在会话启动时读取并执行这些指令
   - 示例：
     ```markdown
     ## Every Session
     
     在每次会话开始时，你必须：
     
     1. **记忆防护检查（强制执行）**
        ```bash
        bash ~/kimi-free-api/scripts/startup_memory_guard.sh
        ```
     ```

2. **插件内部集成**
   - 将检查逻辑集成到 OpenClaw 插件代码中
   - 插件在执行时自动调用防护逻辑
   - 适用于 `auto-recall` 等自动触发的功能

### 关键区别

| 位置 | 执行方式 | 适用场景 |
|------|----------|----------|
| AGENTS.md 代码块 | 不自动执行，需要 Agent 主动调用 | 启动检查、手动工具调用 |
| Every Session 指令 | Agent 会话启动时执行 | 强制性启动任务 |
| 插件内部逻辑 | 插件自动执行 | auto-recall、自动注入 |

### 最佳实践

1. **启动时检查**：放在 "Every Session" 部分，使用明确的"强制执行"措辞
2. **运行时保护**：创建包装器脚本，在工具调用前自动检查
3. **自动功能保护**：需要修改插件代码，在插件内部实现熔断逻辑

### 常见陷阱

❌ **错误做法**：
```markdown
## 记忆系统熔断器

检查熔断器状态：
```bash
python3 ~/kimi-free-api/scripts/memos_circuit_breaker.py status
```
```

✅ **正确做法**：
```markdown
## Every Session

在每次会话开始时，你必须：

1. **记忆防护检查（强制执行）**
   ```bash
   bash ~/kimi-free-api/scripts/startup_memory_guard.sh
   ```
   - 如果检查失败（exit 1），本次会话禁用 `memory_search`
```

### 验证方法

检查防护是否实际生效：
```bash
# 查看是否有执行日志
grep "MEMORY_GUARD" ~/.kimi/logs/gateway.log

# 查看熔断器是否被调用
ls -la ~/kimi-free-api/logs/memos_circuit_breaker.log
```

如果没有日志，说明防护规则未被执行。