# SimplerMem 深度学习指南

**从零到精通 - SimplerMem记忆优化系统完整教程**

---

## 📚 目录

1. [核心概念](#1-核心概念)
2. [三阶段架构](#2-三阶段架构)
3. [实现原理](#3-实现原理)
4. [使用实践](#4-使用实践)
5. [进阶技巧](#5-进阶技巧)
6. [故障排查](#6-故障排查)

---

## 1. 核心概念

### 1.1 为什么需要SimplerMem？

**问题**: 传统AI记忆系统的困境

```
用户: 嗯
AI: 好的
用户: 昨天我看到天山铝业有重组传闻
AI: 我帮你查查
用户: 好的
AI: 找到了信息...
用户: 不错
```

**痛点**:
- 💸 **Token浪费**: "嗯""好的"等噪声占用大量token
- ⏰ **时间漂移**: "昨天"的含义随时间变化，1个月后变成"上个月某天"
- 📈 **线性增长**: 记忆量随对话增长，最终超出上下文窗口
- 🔍 **检索困难**: 关键信息淹没在噪声中

**SimplerMem的解决方案**:

1. **时间归一化** - "昨天" → "2026-02-12T15:30:00"
2. **密度过滤** - 自动丢弃"嗯""好的"等低价值内容
3. **语义压缩** - 合并相似记忆，减少冗余

**效果**:
- ✅ Token效率提升 42%
- ✅ 记忆压缩率 26-45%
- ✅ 时间信息永久准确

---

### 1.2 核心理念

SimplerMem基于三个关键洞察：

#### 洞察1: 不是所有对话都值得记住

**信息密度公式** (简化版):
```python
density = (实体数量 × 0.3) + (关键词数量 × 0.2) + (长度因子 × 0.5)
```

**示例**:
```
"嗯嗯，好的" → 密度 0.1 (丢弃)
"天山铝业ROE 18.2%" → 密度 0.8 (保存)
```

#### 洞察2: 时间是记忆的灵魂

相对时间会"腐烂":
```
今天写入: "昨天开会"
30天后查询: "昨天" = 哪一天? ❌
```

绝对时间永远准确:
```
写入: "2026-02-12T14:00:00开会"
任何时候查询: 精确定位到那一刻 ✅
```

#### 洞察3: 语义可以压缩

**原始记忆** (3条, 150 tokens):
```
记忆1: 天山铝业ROE达到18.2%
记忆2: 天山铝业净利润增长30%
记忆3: 天山铝业资产负债率下降到45%
```

**压缩后** (1条, 60 tokens):
```
天山铝业财务数据: ROE 18.2%, 净利润+30%, 资产负债率45%
```

---

## 2. 三阶段架构

SimplerMem采用三阶段流水线处理：

```
输入对话
    ↓
┌─────────────────────────────────┐
│ Stage A: 语义结构化压缩         │
│ - 时间归一化                    │
│ - 密度过滤                      │
│ - 记忆原子化                    │
└──────────────┬──────────────────┘
               ↓
┌─────────────────────────────────┐
│ Stage B: 在线语义合成           │
│ - 亲和力评分                    │
│ - 递归巩固                      │
└──────────────┬──────────────────┘
               ↓
┌─────────────────────────────────┐
│ Stage C: 意图感知检索           │
│ - 复杂度估计                    │
│ - 混合调度 (符号+BM25+语义)    │
└──────────────┬──────────────────┘
               ↓
        优化后的记忆
```

---

### 2.1 Stage A: 语义结构化压缩

#### 组件1: 时间归一化 (TimeNormalizer)

**目标**: 将相对时间转换为绝对时间

**支持的时间表达**:
- 中文: 昨天、今天、明天、上午、下午、晚上
- 英文: yesterday, today, tomorrow, morning, afternoon
- 相对: 刚才、一会儿、稍后

**转换规则**:
```python
# 示例1: 相对日期
"昨天下午3点" → "2026-02-12T15:00:00"

# 示例2: 模糊时间
"今天早上" → "2026-02-13T08:00:00"

# 示例3: 未来时间
"明天开盘" → "2026-02-14T09:30:00" (根据上下文推断)
```

**实现代码**:
```python
from memory.processors import TimeNormalizer

normalizer = TimeNormalizer()
text = "我昨天看到天山铝业有重组传闻"
result = normalizer.normalize(text)

print(result['normalized_text'])
# 输出: 我2026-02-12T11:40:00看到天山铝业有重组传闻
```

**原理**:
1. 正则匹配相对时间表达
2. 根据当前时间计算绝对时间
3. 生成ISO 8601格式时间戳
4. 替换原文本中的相对表达

---

#### 组件2: 密度过滤 (DensityFilter)

**目标**: 过滤低价值对话，只保留高信息密度内容

**评分维度**:

1. **实体新颖性** (40%权重)
   - 检测命名实体 (人名、公司、产品、地点)
   - 计算实体在已有记忆中的新颖度

2. **语义散度** (30%权重)
   - 与前序文本的差异度
   - 使用词汇重叠计算

3. **长度因子** (30%权重)
   - 字符数量 (过短=噪声)
   - 信息密度 (实体/字符比)

**评分公式**:
```python
score = (entity_novelty * 0.4) + (semantic_divergence * 0.3) + (length_factor * 0.3)

if score >= 0.35:
    return "STORE"  # 保存
else:
    return "REDUNDANT"  # 丢弃
```

**示例**:
```python
from memory.processors import DensityFilter

filter = DensityFilter(threshold=0.35)

# 低密度 (噪声)
print(filter.score("嗯嗯，好的"))  # 0.05 → REDUNDANT
print(filter.score("谢谢"))        # 0.10 → REDUNDANT

# 高密度 (有价值)
print(filter.score("天山铝业ROE达到18.2%"))  # 0.85 → STORE
print(filter.score("明天下午2点开会"))       # 0.65 → STORE
```

**噪声模式识别**:
```python
noise_patterns = [
    r'^(嗯|好|OK|ok)$',           # 确认词
    r'^(谢谢|thanks)$',           # 感谢词
    r'^(哈哈|呵呵)$',             # 语气词
    r'^(收到|了解|明白)$',        # 理解词
]
```

---

#### 组件3: 记忆原子化 (AtomizerEngine)

**目标**: 将复杂句子分解为独立的原子事实

**指代消解**:
```python
# 输入
"Alice说她明天会准备材料，Bob表示同意"

# 原子化后
[
    "Alice明天会准备材料",
    "Bob同意Alice的安排",
    "Alice = 项目经理 (通过上下文识别)",
    "Bob = 团队成员"
]
```

**实现原理**:

1. **依存句法分析**
   - 识别主谓宾结构
   - 提取子句

2. **指代消解**
   - "她" → "Alice"
   - "他" → "Bob"
   - 利用LLM进行语义理解

3. **原子拆分**
   - 每个原子包含完整语义
   - 可独立理解

**代码示例**:
```python
from memory.atomizer import AtomizerEngine

atomizer = AtomizerEngine()
text = "Alice说她明天会准备材料"

atoms = atomizer.atomize(text, context={
    'speakers': ['Alice', 'Bob'],
    'time': '2026-02-13T10:00:00'
})

for atom in atoms:
    print(atom)
# 输出:
# Alice明天会准备材料
# Alice指代消解 = Alice (项目经理)
```

---

### 2.2 Stage B: 在线语义合成

#### 组件1: 亲和力评分 (AffinityScorer)

**目标**: 计算两条记忆的相似度，决定是否合并

**评分维度**:

1. **主题相似度** (50%)
   - 共同实体数量
   - 关键词重叠

2. **时间接近度** (30%)
   - 时间戳距离
   - 时间窗口 (默认24小时)

3. **语义连贯性** (20%)
   - 因果关系
   - 引用关系

**亲和力公式**:
```python
affinity = (topic_similarity * 0.5) + 
           (time_proximity * 0.3) + 
           (semantic_coherence * 0.2)

if affinity >= 0.7:
    return "MERGE"  # 合并
else:
    return "SEPARATE"  # 保持独立
```

**示例**:
```python
from memory.synthesis import AffinityScorer

scorer = AffinityScorer()

memory1 = "天山铝业ROE达到18.2%"
memory2 = "天山铝业净利润增长30%"

affinity = scorer.score(memory1, memory2)
print(affinity)  # 0.85 → MERGE
```

---

#### 组件2: 递归巩固 (Consolidator)

**目标**: 自动合并高亲和力记忆

**合并策略**:

1. **列表合并** - 多个事实组成列表
   ```
   记忆1: 天山铝业ROE 18.2%
   记忆2: 天山铝业净利润+30%
   记忆3: 天山铝业资产负债率45%
   
   ↓ 合并
   
   天山铝业财务:
   - ROE 18.2%
   - 净利润+30%
   - 资产负债率45%
   ```

2. **时序合并** - 按时间顺序排列
   ```
   记忆1: 2026-02-10 提出重组方案
   记忆2: 2026-02-12 董事会审议
   记忆3: 2026-02-13 公告通过
   
   ↓ 合并
   
   天山铝业重组进程:
   2026-02-10: 提出方案
   2026-02-12: 董事会审议
   2026-02-13: 公告通过
   ```

3. **因果合并** - 建立因果链
   ```
   记忆1: 原材料价格上涨
   记忆2: 生产成本增加
   记忆3: 毛利率下降
   
   ↓ 合并
   
   因果链: 原材料价格上涨 → 生产成本增加 → 毛利率下降
   ```

**代码示例**:
```python
from memory.synthesis import Consolidator

consolidator = Consolidator()

memories = [
    "天山铝业ROE 18.2%",
    "天山铝业净利润+30%",
    "天山铝业资产负债率45%"
]

consolidated = consolidator.consolidate(memories)
print(consolidated)
# 输出: 天山铝业财务: ROE 18.2%, 净利润+30%, 资产负债率45%
```

---

### 2.3 Stage C: 意图感知检索

#### 组件1: 复杂度估计 (ComplexityEstimator)

**目标**: 根据查询复杂度选择最佳检索策略

**复杂度分类**:

| 复杂度 | 特征 | 策略 |
|--------|------|------|
| **简单** | 单一关键词，无逻辑 | 直接语义搜索 |
| **中等** | 多关键词，简单逻辑 | BM25 + 语义融合 |
| **复杂** | 多条件，时间范围，逻辑运算 | 符号过滤 + 多策略 |

**复杂度评分**:
```python
complexity_score = (
    num_entities * 0.3 +        # 实体数量
    num_logical_ops * 0.4 +     # 逻辑运算 (AND/OR/NOT)
    has_time_constraint * 0.3   # 时间约束
)
```

**示例**:
```python
from memory.retrieval import ComplexityEstimator

estimator = ComplexityEstimator()

# 简单查询
query1 = "天山铝业"
print(estimator.estimate(query1))  # complexity=0.2 → SIMPLE

# 复杂查询
query2 = "2026年2月的天山铝业财务数据，ROE大于15%"
print(estimator.estimate(query2))  # complexity=0.8 → COMPLEX
```

---

#### 组件2: 混合检索器 (HybridRetriever)

**目标**: 根据查询复杂度动态组合多种检索策略

**检索策略**:

1. **语义搜索** (Semantic Search)
   - 使用向量相似度
   - 适合模糊查询

2. **BM25检索** (Keyword Search)
   - 基于词频-逆文档频率
   - 适合精确关键词匹配

3. **符号过滤** (Symbolic Filter)
   - 时间范围过滤
   - 数值范围过滤
   - 逻辑表达式

**调度策略**:
```python
if complexity < 0.3:
    # 简单查询 → 纯语义搜索
    return semantic_search(query)

elif complexity < 0.7:
    # 中等复杂 → BM25 + 语义融合
    bm25_results = bm25_search(query)
    semantic_results = semantic_search(query)
    return merge_results(bm25_results, semantic_results)

else:
    # 高复杂度 → 多阶段检索
    candidates = symbolic_filter(query)  # 符号过滤缩小范围
    bm25_results = bm25_search(query, candidates)
    semantic_results = semantic_search(query, candidates)
    return rank_results(bm25_results, semantic_results)
```

**示例**:
```python
from memory.retrieval import HybridRetriever

retriever = HybridRetriever()

# 索引记忆
memories = [
    "2026-02-10: 天山铝业ROE 18.2%",
    "2026-02-12: 天山铝业净利润+30%",
    "2026-02-13: 天山铝业发布公告"
]
retriever.index(memories)

# 简单查询
results = retriever.search("天山铝业")
# → 使用语义搜索

# 复杂查询
results = retriever.search(
    "2026年2月的天山铝业财务数据，ROE大于15%"
)
# → 符号过滤(时间+数值) + BM25 + 语义融合
```

---

## 3. 实现原理

### 3.1 文件结构

```
memory/
├── processors/              # Stage A: 语义结构化
│   ├── time_normalizer.py   - 时间归一化
│   └── density_filter.py    - 密度过滤
│
├── atomizer/                # Stage A: 记忆原子化
│   ├── coreference_resolver.py      - 指代消解
│   ├── llm_coreference_resolver.py  - LLM指代消解
│   └── atomizer_engine.py           - 原子化引擎
│
├── synthesis/               # Stage B: 语义合成
│   ├── affinity_scorer.py   - 亲和力评分
│   └── consolidator.py      - 递归巩固
│
├── retrieval/               # Stage C: 意图检索
│   ├── complexity_estimator.py  - 复杂度估计
│   ├── bm25_searcher.py        - BM25检索
│   ├── symbolic_retriever.py   - 符号层检索
│   └── hybrid_retriever.py     - 混合调度
│
└── simplemem_integration.py  - 统一接口
```

---

### 3.2 数据流

```
原始对话
    ↓
[时间归一化]
"昨天" → "2026-02-12T15:00:00"
    ↓
[密度过滤]
"嗯嗯好的" → 丢弃
"天山铝业ROE 18.2%" → 保留
    ↓
[记忆原子化]
"Alice说她会准备" → ["Alice会准备", "Alice=项目经理"]
    ↓
[亲和力评分]
计算与已有记忆的相似度
    ↓
[递归巩固]
合并高相似度记忆
    ↓
存储到 MEMORY.md
    ↓
[索引构建]
BM25索引 + 语义向量
    ↓
[混合检索]
支持多策略查询
```

---

## 4. 使用实践

### 4.1 基础使用

#### 安装验证

```bash
cd ~/.openclaw/workspace

# 测试时间归一化
python3 -c "
from memory.processors import TimeNormalizer
tn = TimeNormalizer()
result = tn.normalize('我昨天看到天山铝业')
print(result['normalized_text'])
"

# 测试密度过滤
python3 -c "
from memory.processors import DensityFilter
df = DensityFilter(threshold=0.35)
print('密度:', df.score('天山铝业ROE 18.2%'))
"
```

---

#### 单文件优化

```bash
cd skills/memory-optimizer

# 分析记忆质量
python3 analyze.py --date 2026-02-13

# 优化记忆
python3 optimize.py --date 2026-02-13

# 审核结果
diff -u ../memory/2026-02-13.md ../memory/2026-02-13.optimized.md

# 应用优化
mv ../memory/2026-02-13.optimized.md ../memory/2026-02-13.md
```

---

#### 批量处理

```bash
# 优化最近7天
python3 optimize.py --batch --days 7

# 分析所有记忆
python3 analyze.py --all

# 清理旧的优化文件
rm ../memory/*.optimized.md
```

---

### 4.2 高级技巧

#### 技巧1: 调整密度阈值

```bash
# 严格模式 (只保留高价值内容)
python3 optimize.py --threshold 0.5

# 宽松模式 (保留更多内容)
python3 optimize.py --threshold 0.25

# 自定义阈值
python3 optimize.py --threshold 0.4
```

**选择建议**:
- 0.25: 日常对话，保留大部分内容
- 0.35: **推荐默认值**，平衡效果
- 0.50: 技术讨论，只保留核心信息
- 0.70: 关键决策，极度压缩

---

#### 技巧2: 编程接口

```python
#!/usr/bin/env python3
"""自定义优化脚本"""
import sys
sys.path.insert(0, '/home/node/.openclaw/workspace')

from memory.simplemem_integration import SimpleMemPreprocessor

# 初始化
preprocessor = SimpleMemPreprocessor(
    enabled=True,
    time_normalization=True,
    density_filtering=True,
    density_threshold=0.35
)

# 处理单段文本
text = """
昨天我看到天山铝业有重组传闻。
今天早上查了一下，ROE达到18.2%。
明天开盘可能会涨。
"""

result = preprocessor.process_memory_text(text)

if result['should_store']:
    print("✅ 应该保存")
    print("优化后内容:")
    print(result['content'])
    print("\n处理日志:")
    for log in result['processing_log']:
        print(f"  - {log['step']}: {log['status']}")
else:
    print("❌ 密度过低，不建议保存")
```

---

#### 技巧3: 与Git集成

```bash
# .git/hooks/pre-commit
#!/bin/bash
# 提交前自动优化记忆

cd skills/memory-optimizer

# 优化今天的记忆
python3 optimize.py --quiet

# 检查是否有优化文件
if ls ../memory/*.optimized.md 1> /dev/null 2>&1; then
    echo "⚠️  发现优化文件，请审核后提交:"
    ls ../memory/*.optimized.md
    exit 1
fi

exit 0
```

---

## 5. 进阶技巧

### 5.1 性能优化

#### 减少Token消耗

```python
# 配置更激进的密度过滤
preprocessor = SimpleMemPreprocessor(
    density_threshold=0.50,  # 提高阈值
    time_normalization=True,
    density_filtering=True
)
```

#### 批量处理加速

```bash
# 并行处理多个文件
for date in $(seq -f "2026-02-%02g" 1 13); do
    python3 optimize.py --date $date &
done
wait
```

---

### 5.2 质量监控

#### 创建质量仪表盘

```bash
#!/bin/bash
# quality_dashboard.sh

echo "📊 SimplerMem质量仪表盘"
echo "========================"

for file in memory/20*.md; do
    date=$(basename "$file" .md)
    
    # 分析密度
    density=$(python3 skills/memory-optimizer/analyze.py --date $date 2>/dev/null | 
              grep "平均密度" | 
              awk '{print $3}')
    
    # 统计tokens
    tokens=$(wc -w < "$file")
    
    echo "$date: 密度=$density, Tokens=$tokens"
done
```

---

### 5.3 自定义扩展

#### 添加自定义噪声模式

编辑 `memory/processors/density_filter.py`:

```python
self.noise_patterns = [
    # 原有模式
    r'^(嗯|好|OK)$',
    
    # 自定义模式
    r'^(明白了|知道了|懂了)$',      # 理解确认
    r'^(好吧|行吧|那就这样)$',      # 无奈接受
    r'^\d+$',                        # 纯数字
]
```

#### 自定义高价值指标

```python
self.high_value_indicators = {
    # 原有指标
    '公司', '产品', '会议',
    
    # 自定义指标
    '策略', '方案', '预算',           # 决策相关
    'ROE', 'ROA', '毛利率',           # 财务指标
    '交付', '上线', '发布',           # 里程碑
}
```

---

## 6. 故障排查

### 6.1 常见问题

#### 问题1: 时间归一化不准确

**症状**: "昨天"被转换为错误的日期

**原因**: 
- 系统时区设置错误
- 参考时间不正确

**解决**:
```python
# 显式设置参考时间
from datetime import datetime
normalizer = TimeNormalizer(reference_time=datetime(2026, 2, 13, 15, 30))
```

---

#### 问题2: 密度过滤过于严格

**症状**: 重要内容被过滤掉

**解决**:
```bash
# 降低阈值
python3 optimize.py --threshold 0.25

# 或编辑配置
# auto_optimize.py:
# AUTO_APPLY_THRESHOLD = 0.25
```

---

#### 问题3: 优化结果异常

**症状**: `.optimized.md` 内容错误

**诊断**:
```bash
# 检查SimplerMem组件
python3 -c "
from memory.simplemem_integration import SimpleMemPreprocessor
print('✅ SimplerMem可用')
"

# 查看详细日志
python3 optimize.py --date 2026-02-13 2>&1 | tee optimize.log
```

---

#### 问题4: 自动化未运行

**症状**: 20小时后仍未优化

**检查**:
```bash
# 查看状态文件
cat memory/optimization_state.json

# 手动触发
rm memory/optimization_state.json
python3 skills/memory-optimizer/auto_optimize.py
```

---

### 6.2 性能调优

#### Token使用分析

```bash
#!/bin/bash
# token_analysis.sh

echo "Token使用对比"
echo "=============="

for file in memory/20*.md; do
    base=$(basename "$file" .md)
    orig_tokens=$(wc -w < "$file")
    
    if [ -f "memory/$base.optimized.md" ]; then
        opt_tokens=$(wc -w < "memory/$base.optimized.md")
        saved=$((orig_tokens - opt_tokens))
        ratio=$(echo "scale=1; $saved * 100 / $orig_tokens" | bc)
        echo "$base: $orig_tokens → $opt_tokens (节省 $ratio%)"
    fi
done
```

---

## 📚 参考资料

### 论文与文档

- **SimplerMem论文**: https://arxiv.org/abs/2601.02553
- **实现文档**: `memory/README.md`
- **API文档**: `memory/simplemem_integration.py`

### 技能文档

- **使用指南**: `skills/memory-optimizer/SKILL.md`
- **快速入门**: `skills/memory-optimizer/QUICKSTART.md`
- **自动化配置**: `skills/memory-optimizer/AUTOMATION.md`
- **本文档**: `skills/memory-optimizer/LEARNING_GUIDE.md`

### 测试与示例

- **单元测试**: `memory/tests/test_*.py`
- **端到端测试**: `memory/tests/test_end_to_end_simplemem.py`
- **完整演示**: `memory/tests/demo_simplemem_complete.py`

---

## ✅ 学习检查清单

完成以下检查，确保掌握SimplerMem：

- [ ] 理解三阶段架构 (Stage A/B/C)
- [ ] 能够解释时间归一化的原理和价值
- [ ] 理解密度过滤的评分公式
- [ ] 知道如何调整密度阈值
- [ ] 掌握analyze.py和optimize.py的使用
- [ ] 了解自动化配置 (auto_optimize.py)
- [ ] 能够解读optimization_state.json
- [ ] 知道如何审核和应用.optimized.md
- [ ] 理解混合检索的调度策略
- [ ] 能够自定义噪声模式和高价值指标

---

**版本**: v1.0.0  
**作者**: OpenClaw Memory Team  
**最后更新**: 2026-02-13

**祝学习愉快！🚀**
