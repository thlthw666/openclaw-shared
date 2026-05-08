# CocoIndex 核心设计原理

## 缓存键设计

CocoIndex 使用双重哈希策略：

```python
cache_key = hash(code_ast) + hash(input_content)
```

### 设计原理

- `hash(code_ast)`：代码逻辑变化时自动失效缓存
  - 通过 AST 哈希而非源码字符串，忽略格式变化
  - 确保逻辑变更时不会使用过期结果

- `hash(input_content)`：输入数据变化时重新计算
  - 输入不变则复用缓存
  - 支持复杂数据结构的稳定哈希

- 两者结合：既保证正确性，又最大化缓存命中率

## 状态验证机制

### 核心 API

```python
def __coco_memo_state__(prev_state):
    """状态验证器
    
    Args:
        prev_state: 上次缓存时的状态快照
        
    Returns:
        (new_state, memo_valid): 新状态和缓存是否有效
    """
    new_state = get_current_state()
    memo_valid = (new_state == prev_state)
    return (new_state, memo_valid)
```

### 为什么需要状态验证

1. **捕获外部依赖变化**
   - 文件 mtime 变化
   - 数据库版本更新
   - 环境变量修改

2. **自定义新鲜度判断**
   - 不同场景有不同的"过期"定义
   - 灵活的验证逻辑

3. **双重返回值设计**
   - `new_state`：更新状态快照
   - `memo_valid`：决定是否复用缓存

## 声明式 API 设计

### 核心思想

开发者只需声明"要做什么"，框架自动计算"哪些需要重算"。

### 实现方式

```python
@coco.fn(memo=True)
async def process_data(input_data):
    # 业务逻辑
    return result
```

框架自动处理：
- 缓存键计算
- 状态验证
- 增量更新
- 依赖追踪

## 性能优化策略

### 1. 哈希计算优化

- 使用 SHA256 前 16 位作为缓存键
- 平衡碰撞概率和存储空间

### 2. 状态快照设计

```python
# 高效的 mtime 哈希
mtimes = [f.stat().st_mtime for f in files]
state_hash = hashlib.sha256(json.dumps(mtimes).encode()).hexdigest()[:16]
```

### 3. 缓存存储

- JSON 格式存储，易于调试
- 文件系统缓存，无需额外依赖
- 支持扩展到 Redis/PostgreSQL

## 与 CocoIndex 的差异

| 特性 | CocoIndex | 简化版 |
|------|-----------|--------|
| 存储后端 | PostgreSQL | 文件系统 |
| 依赖追踪 | 自动 | 手动 |
| 可观测性 | CocoInsight 面板 | 日志输出 |
| 并发控制 | Rust 内核 | Python 单线程 |
| 数据血缘 | 内置 | 不支持 |

## 适用场景

### 高价值场景

1. **知识库编译**：文章变化频率低，编译耗时长
2. **代码索引**：只需重新索引变化的文件
3. **数据管道**：ETL 流程中的增量更新
4. **报告生成**：数据源未变化时复用缓存

### 不适用场景

1. **实时计算**：每次输入都不同
2. **随机性任务**：结果不可复现
3. **副作用操作**：如发送邮件、写数据库
