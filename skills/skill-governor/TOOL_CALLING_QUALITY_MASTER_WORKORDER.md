# OpenClaw 工具调用质量保证体系 - 总工单

**创建时间**: 2026-05-05 08:20  
**触发来源**: 文章《DeepSeek V4 Pro「6/10 次击败 Opus 4.7」！开发者怒揭真相》  
**核心启发**: 开源模型工具调用差,90% 是 harness 的锅,不是模型本身的问题

---

## 🎯 总目标

建立 OpenClaw 工具调用质量保证体系,实现:
1. **自查**: 发现当前 harness 的问题
2. **监控**: 持续追踪工具调用质量
3. **修复**: validate-then-repair 机制
4. **进化**: 自动学习与改进

---

## 📋 工单分解

### 阶段 1: 诊断与发现 (Diagnostics & Discovery)

#### WO-TC-101: OpenClaw 工具调用 Harness 自查
**目标**: 识别当前 OpenClaw 工具调用实现中的问题  
**输入**: OpenClaw 源码 `/usr/lib/node_modules/openclaw/`  
**输出**: `reports/tool-calling-harness-audit.md`  
**检查项**:
- [ ] JSON schema 验证机制是否完整?
- [ ] optional 字段处理: null vs 省略
- [ ] 数组类型处理: 是否会误传字符串/空对象?
- [ ] 错误恢复机制: 直接失败 vs repair?
- [ ] 多轮工具调用支持情况
- [ ] 不同模型的格式适配

**参考**: 文章提到的 4 类典型错误
- optional 字段传 null 而非省略
- 该返回数组却返回 JSON 字符串
- 该返回数组却返回空对象 `{}`
- 该返回数组却返回裸字符串

**脚本**: `scripts/diagnostics/audit_tool_calling_harness.py`  
**预计时间**: 2 小时

---

#### WO-TC-102: 工具调用失败日志分析
**目标**: 从历史日志中提取工具调用失败案例并分类  
**输入**: `logs/` 目录下的所有日志  
**输出**: `reports/tool-calling-failure-analysis.md`  
**分类维度**:
- 格式错误 (4 类典型问题)
- 参数错误
- 超时
- 模型链故障
- 其他

**脚本**: `scripts/diagnostics/analyze_tool_calling_failures.py`  
**预计时间**: 1.5 小时

---

### 阶段 2: 监控与度量 (Monitoring & Metrics)

#### WO-TC-201: 工具调用质量监控系统
**目标**: 建立持续监控机制,追踪工具调用成功率  
**输入**: 实时工具调用日志  
**输出**: `memory/tool-call-quality.md` (持续更新)  
**监控指标** (参考 SambaNova):
- 单函数调用成功率
- 多函数调用成功率
- 多轮调用成功率
- JSON Schema 合规率
- 按工具分类的成功率
- 按模型分类的成功率

**脚本**: `scripts/monitoring/tool_call_quality_monitor.py`  
**集成**: 添加到 cron 任务,每小时执行一次  
**预计时间**: 3 小时

---

#### WO-TC-202: 工具调用质量仪表盘
**目标**: 可视化工具调用质量指标  
**输入**: `memory/tool-call-quality.md`  
**输出**: Web 仪表盘 (端口 8081)  
**展示内容**:
- 实时成功率趋势图
- 高频失败工具 Top 10
- 失败原因分布饼图
- 模型对比表

**脚本**: `scripts/visualization/tool_call_dashboard.py`  
**预计时间**: 2 小时

---

### 阶段 3: 修复与优化 (Repair & Optimization)

#### WO-TC-301: validate-then-repair 机制实现
**目标**: 实现文章提到的核心修复策略  
**输入**: 工具调用结果 (可能格式错误)  
**输出**: 修复后的结果  
**修复逻辑**:
1. **先验证**: 用 JSON schema validator 报错
2. **拿路径**: 获取具体的 issue path
3. **精准修**: 按路径修复,不粗暴预处理

**修复规则** (针对 4 类典型问题):
```python
# 规则 1: optional 字段传 null → 删除该字段
if field.optional and value is None:
    del result[field.name]

# 规则 2: 该返回数组却返回字符串 → 包装成数组
if schema.type == "array" and isinstance(value, str):
    result[field.name] = [value]

# 规则 3: 该返回数组却返回空对象 → 改为空数组
if schema.type == "array" and value == {}:
    result[field.name] = []

# 规则 4: 该返回数组却返回裸字符串 → 包装成数组
if schema.type == "array" and isinstance(value, str):
    result[field.name] = [value]
```

**脚本**: `scripts/repair/validate_then_repair.py`  
**预计时间**: 4 小时

---

#### WO-TC-302: 高频失败工具优化
**目标**: 针对失败率最高的 3 个工具,补充格式修复逻辑  
**输入**: WO-TC-102 的分析结果  
**输出**: 
- 修复后的工具调用逻辑
- 修复前后对比报告

**步骤**:
1. 识别失败率 Top 3 工具
2. 分析失败原因
3. 应用 validate-then-repair
4. 回归测试

**脚本**: `scripts/optimization/optimize_high_failure_tools.py`  
**预计时间**: 3 小时

---

### 阶段 4: 技能封装 (Skill Packaging)

#### WO-TC-401: 封装为可复用技能 `tool-call-repair`
**目标**: 将 validate-then-repair 逻辑封装为独立技能  
**输出**: `/root/.openclaw/skills/tool-call-repair/`  
**技能结构**:
```
tool-call-repair/
├── SKILL.md
├── scripts/
│   ├── repair.py              # 主修复脚本
│   ├── validate.py            # 验证脚本
│   └── analyze_failure.py     # 失败分析
├── references/
│   ├── 4-typical-errors.md    # 4 类典型错误
│   └── repair-rules.md        # 修复规则
└── tests/
    └── test_repair.py
```

**SKILL.md 内容**:
- 触发场景: 工具调用失败时
- 核心能力: validate-then-repair
- 支持的错误类型: 4 类典型问题
- 使用示例

**脚本**: 手动创建技能目录结构  
**预计时间**: 2 小时

---

#### WO-TC-402: 技能集成测试
**目标**: 验证 `tool-call-repair` 技能可用性  
**测试用例**:
- 测试 4 类典型错误的修复
- 测试多轮工具调用场景
- 测试不同模型的兼容性

**脚本**: `tests/test_tool_call_repair_skill.py`  
**预计时间**: 1.5 小时

---

### 阶段 5: 自动进化 (Auto Evolution)

#### WO-TC-501: 失败驱动学习机制
**目标**: 自动从失败案例中学习新的修复规则  
**输入**: 工具调用失败日志  
**输出**: 新的修复规则 (追加到 `repair-rules.md`)  
**学习流程**:
1. 检测到新类型的失败
2. 分析失败模式
3. 生成修复规则候选
4. 人工审核 (可选)
5. 自动应用到 repair 逻辑

**脚本**: `scripts/evolution/learn_from_failures.py`  
**集成**: 添加到每日维护任务  
**预计时间**: 4 小时

---

#### WO-TC-502: 技能自动进化维护
**目标**: 实现技能的自动更新与优化  
**维护内容**:
- 定期更新修复规则
- 定期更新失败案例库
- 定期更新成功率统计
- 定期清理过时规则

**脚本**: `scripts/evolution/auto_maintain_skill.py`  
**集成**: 添加到 cron 任务,每周执行一次  
**预计时间**: 3 小时

---

#### WO-TC-503: 向 OpenClaw 官方反馈
**目标**: 如果发现明显的 harness 问题,提 issue 或 PR  
**输出**: 
- GitHub issue (如果是 bug)
- GitHub PR (如果有修复方案)
- 社区分享文档

**步骤**:
1. 整理发现的问题
2. 准备复现步骤
3. 提交到 OpenClaw 仓库
4. 分享核心观点

**预计时间**: 2 小时

---

## 📊 执行计划

### 时间估算
- **阶段 1**: 3.5 小时
- **阶段 2**: 5 小时
- **阶段 3**: 7 小时
- **阶段 4**: 3.5 小时
- **阶段 5**: 9 小时
- **总计**: 28 小时 (约 3.5 个工作日)

### 依赖关系
```
WO-TC-101 → WO-TC-102 → WO-TC-201 → WO-TC-301 → WO-TC-401 → WO-TC-501
                ↓           ↓           ↓           ↓           ↓
            WO-TC-202   WO-TC-302   WO-TC-402   WO-TC-502   WO-TC-503
```

### 优先级
1. **P0 (立即)**: WO-TC-101, WO-TC-102 (诊断现状)
2. **P1 (今天)**: WO-TC-201, WO-TC-301 (监控+修复)
3. **P2 (本周)**: WO-TC-302, WO-TC-401, WO-TC-402 (优化+封装)
4. **P3 (本月)**: WO-TC-501, WO-TC-502, WO-TC-503 (进化+反馈)

---

## 🎯 成功标准

### 阶段 1 完成标准
- [ ] 生成完整的 harness 审计报告
- [ ] 识别至少 3 个具体问题
- [ ] 分类历史失败案例 (至少 50 条)

### 阶段 2 完成标准
- [ ] 监控系统正常运行
- [ ] 每小时自动更新质量报告
- [ ] 仪表盘可访问

### 阶段 3 完成标准
- [ ] validate-then-repair 机制可用
- [ ] 至少修复 3 个高频失败工具
- [ ] 修复前后成功率提升 > 20%

### 阶段 4 完成标准
- [ ] `tool-call-repair` 技能可独立调用
- [ ] 通过所有集成测试
- [ ] 文档完整

### 阶段 5 完成标准
- [ ] 失败驱动学习机制运行正常
- [ ] 至少自动学习到 2 条新规则
- [ ] 技能自动维护任务正常执行
- [ ] 向 OpenClaw 官方提交至少 1 个反馈

---

## 📝 交付物清单

### 报告
- [ ] `reports/tool-calling-harness-audit.md`
- [ ] `reports/tool-calling-failure-analysis.md`
- [ ] `memory/tool-call-quality.md`

### 脚本
- [ ] `scripts/diagnostics/audit_tool_calling_harness.py`
- [ ] `scripts/diagnostics/analyze_tool_calling_failures.py`
- [ ] `scripts/monitoring/tool_call_quality_monitor.py`
- [ ] `scripts/visualization/tool_call_dashboard.py`
- [ ] `scripts/repair/validate_then_repair.py`
- [ ] `scripts/optimization/optimize_high_failure_tools.py`
- [ ] `scripts/evolution/learn_from_failures.py`
- [ ] `scripts/evolution/auto_maintain_skill.py`

### 技能
- [ ] `/root/.openclaw/skills/tool-call-repair/`

### 集成
- [ ] Cron 任务配置 (监控 + 自动维护)
- [ ] OpenClaw 官方反馈 (issue/PR)

---

## 🔄 后续迭代

### 短期 (1 个月内)
- 扩展支持更多错误类型
- 优化修复规则的准确率
- 建立跨模型的对比基准

### 中期 (3 个月内)
- 实现自动化的 A/B 测试
- 建立工具调用质量的回归测试套件
- 与其他代理共享修复规则

### 长期 (6 个月内)
- 向 OpenClaw 官方贡献核心修复逻辑
- 建立社区驱动的修复规则库
- 实现跨平台的工具调用质量对比

---

**创建者**: general-agent  
**审核者**: 石头哥  
**状态**: 待执行
