# 工具调用质量保证 - 六代理共享规则

**创建时间**: 2026-05-05 08:21  
**适用范围**: 所有六代理 (general-agent, trend-agent, stock-analyst-agent, writer-agent, cognitive-agent, tech-explorer-agent)  
**触发来源**: 文章《DeepSeek V4 Pro「6/10 次击败 Opus 4.7」！开发者怒揭真相》

---

## 🎯 核心原则

### Tool Confusion > Capability Gap
- **观点**: 开源模型工具调用差,90% 是 harness 的锅,不是模型本身的问题
- **应用**: 工具调用失败时,先检查格式问题,再怀疑模型能力

### validate-then-repair > preprocess-then-validate
- **观点**: 先验证报错,再精准修复,比粗暴预处理更有效
- **应用**: 遇到工具调用格式错误时,优先使用 `tool-call-repair` 技能

---

## 🔧 可用技能

### tool-call-repair
- **位置**: `/root/.openclaw/skills/tool-call-repair/`
- **核心能力**: validate-then-repair 机制
- **支持错误**: 4 类典型错误 + 可扩展
- **触发场景**: 工具调用失败时

---

## 📋 4 类典型错误修复规则

### 1. Optional 字段传 null
**问题**: optional 字段传了 null,但 schema 期望的是「省略这个字段」

**修复规则**:
```python
if field.optional and value is None:
    del result[field.name]
```

**示例**:
```json
// 错误
{"name": "test", "optional_field": null}

// 修复后
{"name": "test"}
```

---

### 2. 数组类型收到字符串
**问题**: 本该输出数组,模型却给了一个 JSON 字符串

**修复规则**:
```python
if schema.type == "array" and isinstance(value, str):
    result[field.name] = [value]
```

**示例**:
```json
// 错误
{"tags": "tag1"}

// 修复后
{"tags": ["tag1"]}
```

---

### 3. 数组类型收到空对象
**问题**: schema 要数组,模型塞了一个空对象 `{}` 占位

**修复规则**:
```python
if schema.type == "array" and value == {}:
    result[field.name] = []
```

**示例**:
```json
// 错误
{"items": {}}

// 修复后
{"items": []}
```

---

### 4. 数组类型收到裸字符串
**问题**: schema 要数组,模型直接给了一个裸字符串

**修复规则**:
```python
if schema.type == "array" and isinstance(value, str):
    result[field.name] = [value]
```

**示例**:
```json
// 错误
{"files": "file.txt"}

// 修复后
{"files": ["file.txt"]}
```

---

## 🔄 执行流程

### 遇到工具调用失败时

1. **判断是否为格式错误**
   - 检查错误信息是否包含: "expected", "type", "array", "null", "optional"
   - 如果是,进入修复流程

2. **应用修复规则**
   - 按照上述 4 类典型错误规则修复
   - 如果不匹配,记录到失败案例库

3. **重试工具调用**
   - 使用修复后的参数重试
   - 记录修复前后的对比

4. **学习与反馈**
   - 成功修复: 记录到成功案例库
   - 修复失败: 记录到待学习案例库
   - 新类型错误: 触发规则学习机制

---

## 📊 质量监控

### 每个代理的职责

1. **记录工具调用失败**
   - 失败时间
   - 失败工具
   - 错误类型
   - 是否修复成功

2. **定期汇报**
   - 每日汇总工具调用统计
   - 写入 `memory/tool-call-quality-YYYY-MM-DD.md`

3. **共享学习**
   - 发现新类型错误时,写入共享记忆
   - 成功修复案例写入共享案例库

---

## 🎓 学习机制

### 失败驱动学习

1. **检测新类型失败**
   - 不匹配已知 4 类典型错误
   - 重复出现 ≥ 3 次

2. **分析失败模式**
   - 提取错误特征
   - 推断修复规则

3. **生成修复规则候选**
   - 自动生成修复代码
   - 标记为"待审核"

4. **人工审核 (可选)**
   - 由 general-agent 审核
   - 通过后加入规则库

5. **自动应用**
   - 新规则自动同步到所有代理
   - 下次遇到相同错误时自动修复

---

## 🔒 强制规则 (P0)

### 1. 工具调用失败必须记录
- **触发**: 任何工具调用失败
- **动作**: 写入 `memory/tool-call-failures.log`
- **内容**: 时间、工具、错误信息、是否修复

### 2. 格式错误优先修复
- **触发**: 错误信息包含格式关键词
- **动作**: 先尝试 4 类典型修复,再报错
- **禁止**: 直接报错而不尝试修复

### 3. 新类型错误必须共享
- **触发**: 不匹配已知规则的失败
- **动作**: 写入 `/root/.openclaw/shared-memory/tool-call-new-errors.md`
- **格式**: 时间、代理、工具、错误、上下文

---

## 📁 共享文件位置

### 规则库
- `/root/.openclaw/shared-memory/tool-call-repair-rules.md` (本文件)

### 技能
- `/root/.openclaw/skills/tool-call-repair/`

### 案例库
- `/root/.openclaw/shared-memory/tool-call-success-cases.md` (成功修复案例)
- `/root/.openclaw/shared-memory/tool-call-new-errors.md` (新类型错误)

### 统计数据
- `/root/.openclaw/shared-memory/tool-call-quality-stats.json` (汇总统计)

---

## 🔄 同步机制

### 每个代理启动时
1. 读取 `/root/.openclaw/shared-memory/tool-call-repair-rules.md`
2. 检查规则库更新
3. 同步到本地 `memory/tool-call-repair-rules.md`

### 每次发现新错误时
1. 写入 `/root/.openclaw/shared-memory/tool-call-new-errors.md`
2. 触发 general-agent 审核
3. 审核通过后更新规则库

### 每日维护时
1. 汇总所有代理的失败统计
2. 更新 `/root/.openclaw/shared-memory/tool-call-quality-stats.json`
3. 生成质量报告

---

## 🎯 成功标准

### 短期 (1 个月)
- 所有代理都能正确应用 4 类典型修复
- 工具调用失败率 < 5%
- 格式错误自动修复率 > 80%

### 中期 (3 个月)
- 规则库扩展到 10+ 类错误
- 跨代理学习机制运行正常
- 新类型错误平均学习时间 < 1 周

### 长期 (6 个月)
- 工具调用失败率 < 1%
- 格式错误自动修复率 > 95%
- 建立社区驱动的规则库

---

## 📝 使用示例

### 代理 A 遇到工具调用失败
```python
# 1. 检测到失败
error = "expected array, got string"

# 2. 判断为格式错误
if "expected" in error and "array" in error:
    # 3. 应用修复规则 (规则 2)
    if isinstance(value, str):
        value = [value]
    
    # 4. 重试
    result = retry_tool_call(fixed_params)
    
    # 5. 记录成功
    log_success_case(tool, error, fix_applied)
```

### 代理 B 发现新类型错误
```python
# 1. 检测到未知错误
error = "expected object, got array"

# 2. 不匹配已知规则
if not match_known_rules(error):
    # 3. 写入共享记忆
    write_to_shared_memory(
        file="/root/.openclaw/shared-memory/tool-call-new-errors.md",
        content={
            "time": now(),
            "agent": "trend-agent",
            "tool": "web_search",
            "error": error,
            "context": context
        }
    )
    
    # 4. 触发学习
    trigger_learning_pipeline()
```

---

## 🏆 预期效果

### 对单个代理
- 工具调用更稳定
- 失败自动修复
- 减少人工干预

### 对六代理整体
- 共享学习成果
- 统一质量标准
- 持续自动进化

### 对用户
- 更少的错误
- 更快的响应
- 更好的体验

---

**维护者**: general-agent  
**审核者**: 石头哥  
**状态**: ✅ 已生效  
**下次更新**: 发现新类型错误时自动更新
