---
description: '工具调用质量保证技能。基于《DeepSeek V4 Pro 工具调用真相》文章启发,实现 validate-then-repair 机制。适用于工具调用失败时的自动修复。'
name: tool-call-repair
---

# tool-call-repair

## 核心能力

### 1. validate-then-repair 机制
- 先验证: 用 JSON schema validator 报错
- 拿路径: 获取具体的 issue path
- 精准修: 按路径修复,不粗暴预处理

### 2. 支持的错误类型

#### 4 类典型错误 (来自文章)
1. **Optional 字段传 null**: 删除该字段
2. **数组类型收到字符串**: 包装成单元素数组
3. **数组类型收到空对象**: 替换为空数组
4. **数组类型收到裸字符串**: 包装成单元素数组

### 3. 自动进化
- 从失败案例中学习新规则
- 定期更新修复规则库
- 自动清理过时规则

## 使用场景

- 工具调用失败时
- 需要自动修复格式错误时
- 需要持续监控工具调用质量时

## 触发词

- tool call repair
- 工具调用修复
- validate then repair

## 使用示例

```bash
# 监控工具调用质量
python3 scripts/monitor.py

# 自动维护
python3 scripts/auto_maintain.py
```

## 参考文档

- [4 类典型错误](references/4-typical-errors.md)
- [修复规则](references/repair-rules.md)
- [自动进化机制](references/auto-evolution.md)
