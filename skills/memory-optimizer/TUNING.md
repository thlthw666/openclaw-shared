# SimplerMem性能参数调优指南

**文档版本**: 1.0  
**创建时间**: 2026-02-13 18:16 UTC  
**适用场景**: 记忆优化性能调整

---

## 🎯 当前配置

### 默认参数 (optimize.py)

```python
MemoryOptimizer(
    time_normalization=True,      # 时间归一化
    density_filtering=True,        # 密度过滤
    density_threshold=0.35,        # 密度阈值
    verbose=True                   # 详细输出
)
```

---

## 📊 参数说明

### 1. time_normalization (时间归一化)

**作用**: 将绝对时间转换为相对时间

**示例**:
```
优化前: "2026-02-13 15:30 完成任务"
优化后: "T+0 15:30 完成任务"
```

**建议值**:
- ✅ `True` (推荐) - 减少token消耗，提升可读性
- ❌ `False` - 仅在需要精确时间戳时使用

**影响**: 
- Token节省: ~5-10%
- 可读性: 提升

---

### 2. density_filtering (密度过滤)

**作用**: 过滤低信息密度的文本

**判断标准**:
- 信息量 / 文本长度
- 关键词密度
- 结构化程度

**建议值**:
- ✅ `True` (推荐) - 自动过滤无效内容
- ⚠️ `False` - 保留所有内容（仅调试用）

**影响**:
- Token节省: ~20-40%
- 质量提升: 显著

---

### 3. density_threshold (密度阈值)

**作用**: 设置密度过滤的阈值

**当前值**: `0.35` (35%)

**调优策略**:

| 阈值 | 效果 | 适用场景 |
|------|------|----------|
| **0.2-0.3** | 宽松 | 保留更多细节，适合初期积累 |
| **0.35** | 平衡 ⭐ | **默认推荐，平衡质量与数量** |
| **0.4-0.5** | 严格 | 仅保留高价值内容，适合长期记忆 |
| **0.6+** | 极严格 | 仅核心要点，适合摘要场景 |

**建议值**:
- 日常记忆: `0.35` (当前默认)
- 重要事件: `0.25` (放宽保留)
- 长期归档: `0.45` (提高质量)

---

## 🔧 调优场景

### 场景1: Token消耗过高

**问题**: 每日记忆文件过大，消耗大量token

**优化方案**:
```python
# 提高密度阈值，更激进过滤
MemoryOptimizer(
    density_threshold=0.45,  # 从0.35提高到0.45
    density_filtering=True
)
```

**预期效果**:
- Token节省: +15-20%
- 风险: 可能丢失部分细节

**验证方法**:
```bash
python3 optimize.py --threshold 0.45 --date 2026-02-13
# 审查 .optimized.md 确认无重要信息丢失
```

---

### 场景2: 重要信息丢失

**问题**: 过滤太严格，丢失了有用信息

**优化方案**:
```python
# 降低密度阈值，保留更多内容
MemoryOptimizer(
    density_threshold=0.25,  # 从0.35降低到0.25
    density_filtering=True
)
```

**预期效果**:
- 保留率: +20-30%
- 代价: Token消耗增加10-15%

**验证方法**:
```bash
python3 optimize.py --threshold 0.25 --date 2026-02-13
# 对比 .optimized.md 查看保留内容
```

---

### 场景3: 时间戳混乱

**问题**: 相对时间难以理解上下文

**优化方案**:
```python
# 关闭时间归一化
MemoryOptimizer(
    time_normalization=False,  # 保留绝对时间
    density_threshold=0.35
)
```

**预期效果**:
- 时间清晰度: 提升
- 代价: Token消耗增加5-10%

**适用场景**: 需要精确时间线的项目记录

---

### 场景4: 批量历史优化

**问题**: 历史记忆文件需要批量优化

**优化方案**:
```bash
# 批量优化最近7天，使用严格阈值
python3 optimize.py --batch --days 7 --threshold 0.40

# 批量优化最近30天，使用标准阈值
python3 optimize.py --batch --days 30 --threshold 0.35
```

**建议策略**:
- 最近7天: `0.30` (保留更多细节)
- 7-30天: `0.35` (标准过滤)
- 30天+: `0.45` (仅保留要点)

---

## 📊 性能基准

### 典型数据

**输入**: 今日记忆文件 (2026-02-13.md)
- 原始大小: ~15KB
- 原始行数: ~400行
- 原始tokens: ~3,500

**优化后** (threshold=0.35):
- 优化大小: ~9KB (-40%)
- 优化行数: ~250行 (-37.5%)
- 优化tokens: ~2,100 (-40%)

**时间消耗**: <1秒

---

## 🎯 推荐配置

### 配置1: 平衡型 (默认) ⭐

```python
MemoryOptimizer(
    time_normalization=True,
    density_filtering=True,
    density_threshold=0.35,
    verbose=True
)
```

**适用**: 日常使用，平衡质量与数量

---

### 配置2: 节省型

```python
MemoryOptimizer(
    time_normalization=True,
    density_filtering=True,
    density_threshold=0.45,  # 更严格
    verbose=True
)
```

**适用**: Token预算紧张，需要最大化节省

---

### 配置3: 保守型

```python
MemoryOptimizer(
    time_normalization=True,
    density_filtering=True,
    density_threshold=0.25,  # 更宽松
    verbose=True
)
```

**适用**: 重要项目，不想丢失任何细节

---

### 配置4: 精确型

```python
MemoryOptimizer(
    time_normalization=False,  # 保留绝对时间
    density_filtering=True,
    density_threshold=0.30,
    verbose=True
)
```

**适用**: 需要精确时间线的技术记录

---

## 🔄 动态调整策略

### 根据上下文使用率自动调整

```python
def get_optimal_threshold(context_usage_percent):
    """
    根据上下文使用率返回最优阈值
    
    Args:
        context_usage_percent: 上下文使用百分比 (0-100)
        
    Returns:
        float: 推荐的density_threshold
    """
    if context_usage_percent < 50:
        return 0.25  # 充足，保留更多
    elif context_usage_percent < 70:
        return 0.35  # 正常，标准过滤
    elif context_usage_percent < 85:
        return 0.45  # 紧张，激进过滤
    else:
        return 0.55  # 危急，极限压缩
```

**实现建议**:
1. 在Heartbeat中检查session_status
2. 根据token使用率动态调整
3. 记录调整历史到日志

---

## 📋 验证清单

### 优化后必须检查

- [ ] 阅读 `.optimized.md` 文件
- [ ] 确认无关键信息丢失
- [ ] 对比压缩率是否合理
- [ ] 检查时间归一化是否正确
- [ ] 验证结构化程度

### 替换原文件前

- [ ] 备份原文件
- [ ] Git commit当前状态
- [ ] 确认优化效果满意

```bash
# 安全替换流程
cp memory/2026-02-13.md memory/2026-02-13.md.backup
mv memory/2026-02-13.optimized.md memory/2026-02-13.md
git add memory/2026-02-13.md
git commit -m "refactor: Optimize memory with SimplerMem (threshold=0.35)"
```

---

## 🎓 最佳实践

### 1. 渐进式调优

**不要**:
- ❌ 一次性大幅改变参数
- ❌ 不验证直接批量替换

**应该**:
- ✅ 小步迭代，单文件测试
- ✅ 逐步调整，观察效果
- ✅ 记录参数与效果的关系

---

### 2. A/B测试

```bash
# 测试不同阈值效果
python3 optimize.py --threshold 0.30 --date 2026-02-13
mv memory/2026-02-13.optimized.md memory/2026-02-13.opt30.md

python3 optimize.py --threshold 0.35 --date 2026-02-13
mv memory/2026-02-13.optimized.md memory/2026-02-13.opt35.md

python3 optimize.py --threshold 0.40 --date 2026-02-13
mv memory/2026-02-13.optimized.md memory/2026-02-13.opt40.md

# 对比三个版本，选择最优
diff memory/2026-02-13.opt30.md memory/2026-02-13.opt35.md
```

---

### 3. 定期审查

**建议频率**:
- 每周审查一次优化效果
- 每月调整一次参数
- 重大项目前降低阈值
- 项目结束后提高阈值

---

## 📝 参数调整日志

### 记录格式

```markdown
## 2026-02-13 参数调整

**调整前**: threshold=0.35
**调整后**: threshold=0.40
**原因**: Token使用率达到70%，需要节省
**效果**: 压缩率从40%提升到48%
**副作用**: 无，关键信息保留完整
**决策**: 保留新参数
```

---

## 🚀 未来优化方向

### 1. 智能分类

不同类型内容使用不同阈值:
- 技术代码: 0.25 (保留细节)
- 日常对话: 0.45 (精简内容)
- 重要决策: 0.20 (完整保留)

### 2. 上下文感知

根据最近查询频率动态调整:
- 高频查询内容: 降低阈值保留
- 低频查询内容: 提高阈值压缩

### 3. 多维度评分

不仅考虑密度，还考虑:
- 时效性 (最近的更重要)
- 关联性 (被引用的更重要)
- 唯一性 (独特信息更重要)

---

## 📞 获取帮助

### 测试当前配置

```bash
cd ~/.openclaw/workspace/skills/memory-optimizer
python3 optimize.py --help
```

### 查看优化效果

```bash
python3 optimize.py --date 2026-02-13
cat memory/2026-02-13.optimized.md
```

### 批量处理

```bash
python3 optimize.py --batch --days 7 --threshold 0.35
```

---

**总结**: 默认配置 `threshold=0.35` 适合大多数场景。根据token使用情况和信息重要性动态调整。

*文档维护: AI Agent*  
*最后更新: 2026-02-13 18:16 UTC*
