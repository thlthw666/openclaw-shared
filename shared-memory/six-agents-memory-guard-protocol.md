# 六代理记忆防护协议

**版本**: v1.0  
**生效日期**: 2026-05-03  
**适用范围**: general-agent, trend-agent, stock-analyst-agent, writer-agent, cognitive-agent, tech-explorer-agent

---

## 背景

**问题根源**：
- 2026-05-03 发现多次 assistant turn 失败
- 根本原因：记忆插件（memos-local-openclaw-plugin）在上下文过载时仍然注入大量记忆
- 防护规则（R-MEMOS-01/02/03）已定义但从未被实际执行

**核心发现**：
- AGENTS.md 里的 bash 代码块只是"文档示例"，OpenClaw 不会自动执行
- Agent 启动时没有主动运行这些检查
- 这导致 auto-recall 可能在上下文过载时仍然注入大量记忆

---

## 防护机制

### 1. 启动时强制检查

**脚本位置**: `scripts/startup_memory_guard.sh`

**检查内容**:
1. 熔断器状态（连续3次失败 → 熔断10分钟）
2. 上下文使用率（> 85% → 禁用 memory_search）

**执行时机**: 每次会话开始时，Agent 必须主动调用

**失败处理**:
- 禁止调用 `memory_search` 工具
- 在 MEMORY.md 中记录熔断事件
- 向用户报告记忆系统已降级

### 2. 运行时防护包装器

**脚本位置**: `scripts/safe_memory_search.sh`

**检查内容**:
1. 熔断器状态
2. 上下文使用率（> 70% 限制注入，> 85% 完全跳过）

**执行时机**: 每次调用 memory_search 前

**降级策略**:
- 上下文 > 70%：只注入最近 2 条记忆
- 上下文 > 85%：完全跳过记忆注入

---

## 实施状态

### 已完成（2026-05-03）

✅ **general-agent**: 防护脚本 + AGENTS.md 更新  
✅ **trend-agent**: 防护脚本 + AGENTS.md 更新  
✅ **stock-analyst-agent**: 防护脚本 + AGENTS.md 更新  
✅ **writer-agent**: 防护脚本 + AGENTS.md 更新  
✅ **cognitive-agent**: 防护脚本 + AGENTS.md 更新  
✅ **tech-explorer-agent**: 防护脚本 + AGENTS.md 更新

### 验证方法

```bash
# 检查防护脚本是否存在
ls -lh /root/.openclaw/workspace-*/scripts/startup_memory_guard.sh

# 检查 AGENTS.md 是否包含强制检查
grep -l "启动强制检查" /root/.openclaw/workspace-*/AGENTS.md

# 手动触发检查
bash /root/.openclaw/workspace-general-agent/scripts/startup_memory_guard.sh
```

---

## 防护规则详解

### R-MEMOS-01: 熔断器降级保护

**触发条件**: `filterRelevant` 失败时

**降级逻辑**:
1. 第一次失败：跳过过滤，注入所有记忆
2. 第二次失败：只注入最近3条记忆
3. 第三次失败：完全跳过记忆注入

**熔断机制**: 连续3次失败后，禁用 auto-recall 10分钟

### R-MEMOS-02: 上下文注入上限保护

**触发条件**: auto-recall 准备注入记忆时

**上限检查**:
- 上下文 > 70%：只注入最近2条记忆
- 上下文 > 85%：完全跳过记忆注入

### R-MEMOS-03: 启动时熔断状态检查

**触发条件**: 每次会话启动时

**检查内容**:
- 熔断器是否处于激活状态
- 上下文使用率是否超标

**失败处理**: 本次会话禁用 memory_search

---

## 维护指南

### 新增代理时

1. 复制防护脚本到新代理的 `scripts/` 目录
2. 在新代理的 AGENTS.md 中添加"启动强制检查"部分
3. 验证脚本可执行权限

### 更新防护逻辑时

1. 修改 `shared-memory/scripts/memos_circuit_breaker.py`
2. 同步更新所有代理的 `startup_memory_guard.sh`
3. 在本文档中记录变更

### 故障排查

**症状**: assistant turn 失败、上下文爆满

**排查步骤**:
1. 检查熔断器状态: `python3 /root/.openclaw/shared-memory/scripts/memos_circuit_breaker.py check`
2. 检查上下文使用率: `session_status`
3. 查看熔断日志: `cat /root/.openclaw/workspace-*/memory/circuit-breaker.log`

---

## 未来优化方向

### 方案A: Agent 层手动防护（已实现）
- ✅ 创建了防护脚本
- ✅ 更新了 AGENTS.md
- ✅ 六代理已同步

### 方案B: 插件层集成（待开发）
- 修改 `memos-local-openclaw-plugin` 插件
- 在 `auto-recall` 逻辑中内置熔断检查
- 这样所有使用该插件的 Agent 都自动受保护

### 方案C: 系统层监控（待开发）
- 添加 watchdog 机制
- 监控上下文使用率和记忆注入频率
- 自动触发降级保护

---

## 参考文档

- `/root/.openclaw/shared-memory/agent-runtime-rules.md` - 运行时规则定义
- `/root/.openclaw/shared-memory/scripts/memos_circuit_breaker.py` - 熔断器实现
- `/root/.openclaw/workspace-general-agent/scripts/startup_memory_guard.sh` - 启动检查脚本
- `/root/.openclaw/workspace-general-agent/scripts/safe_memory_search.sh` - 运行时防护脚本

---

**最后更新**: 2026-05-03 18:47 GMT+8  
**维护者**: general-agent
