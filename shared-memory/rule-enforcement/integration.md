# 规则执行强制机制

> 本文件定义如何将 Evolution-Rules.md 从参考文件变为执行检查点。

---

## 核心机制

### 1. 规则执行器（rule_enforcer.py）

**位置**: `/root/.openclaw/shared-memory/rule-enforcement/rule_enforcer.py`

**用法**:
```bash
# 在执行任务前检查
python3 rule_enforcer.py check --task "读取 https://mp.weixin.qq.com/s/xxx"

# 记录违反
python3 rule_enforcer.py report --agent general-agent --violation '{"type": "url_pattern", "issue": "..."}'
```

**检查类型**:
- URL 模式匹配（mp.weixin.qq.com → wechat-reader）
- 资产优先级违规（直接用 web_fetch 而非 skill）
- 任务模式推荐

### 2. 指标追踪（metrics.py）

**位置**: `/root/.openclaw/shared-memory/rule-enforcement/metrics.py`

**用法**:
```bash
# 查看遵循率报告
python3 metrics.py report

# 查看特定代理遵循率
python3 metrics.py rate general-agent

# 记录检查结果
python3 metrics.py record general-agent false
python3 metrics.py record general-agent true url_pattern
```

### 3. Heartbeat 集成

**触发时机**: 每次 heartbeat 执行

**执行内容**:
1. 检查上次 heartbeat 以来的规则遵循情况
2. 如果发现违规，记录到 error-patterns.md
3. 更新 metrics.json

---

## 规则遵循率目标

| 指标 | 目标 |
|------|------|
| 规则遵循率 | ≥ 95% |
| 规则违反次数 | ≤ 1次/天 |
| 重复违反同一规则 | 0次 |

---

## 违反处理流程

```
检测到违反 → 记录到 error-patterns.md → 更新 metrics → 下次 heartbeat 自检
```

如果同一规则被违反 3 次以上，触发深度反思：
- 分析根因
- 更新规则或增加触发条件
- 必要时回滚到上一个稳定版本

---

## 验证方法

```bash
# 查看当前遵循率
python3 /root/.openclaw/shared-memory/rule-enforcement/metrics.py rate

# 查看详细报告
python3 /root/.openclaw/shared-memory/rule-enforcement/metrics.py report

# 测试规则检查
python3 /root/.openclaw/shared-memory/rule-enforcement/rule_enforcer.py check "读取微信公众号文章"
```

