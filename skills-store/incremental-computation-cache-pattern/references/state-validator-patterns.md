# 状态验证器模式

## 基础模式

### 文件 mtime 验证器

```python
def file_mtime_state(file_path: str):
    """单文件 mtime 验证器"""
    def state_fn(prev_state):
        path = Path(file_path)
        if not path.exists():
            return (None, False)
        
        new_state = path.stat().st_mtime
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    return state_fn
```

### 目录 mtime 验证器

```python
def dir_mtime_state(dir_path: str, pattern: str = "*.md"):
    """目录所有文件 mtime 验证器"""
    def state_fn(prev_state):
        directory = Path(dir_path)
        if not directory.exists():
            return (None, False)
        
        files = sorted(directory.rglob(pattern))
        mtimes = [f.stat().st_mtime for f in files]
        new_state = hashlib.sha256(
            json.dumps(mtimes).encode()
        ).hexdigest()[:16]
        
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    return state_fn
```

## 高级模式

### 内容哈希验证器

```python
def content_hash_state(file_path: str):
    """文件内容哈希验证器（比 mtime 更精确）"""
    def state_fn(prev_state):
        path = Path(file_path)
        if not path.exists():
            return (None, False)
        
        content = path.read_bytes()
        new_state = hashlib.sha256(content).hexdigest()[:16]
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    return state_fn
```

### 组合验证器

```python
def combined_state(*state_fns):
    """组合多个验证器"""
    def state_fn(prev_state):
        prev_states = prev_state or [None] * len(state_fns)
        new_states = []
        all_valid = True
        
        for fn, prev in zip(state_fns, prev_states):
            new, valid = fn(prev)
            new_states.append(new)
            all_valid = all_valid and valid
        
        return (new_states, all_valid)
    return state_fn
```

### 时间窗口验证器

```python
def time_window_state(max_age_seconds: int):
    """时间窗口验证器（缓存过期时间）"""
    def state_fn(prev_state):
        import time
        now = time.time()
        
        if prev_state is None:
            return (now, False)
        
        age = now - prev_state
        memo_valid = age < max_age_seconds
        return (now, memo_valid)
    return state_fn
```

## 实际应用示例

### 技能知识库验证器

```python
def skill_wiki_state(skill_name: str):
    """技能知识库状态验证器"""
    def state_fn(prev_state):
        wiki_dir = Path.home() / ".openclaw" / "skill-wiki" / skill_name
        if not wiki_dir.exists():
            return (None, False)
        
        # 计算所有 markdown 文件的 mtime 哈希
        files = sorted(wiki_dir.rglob("*.md"))
        mtimes = [f.stat().st_mtime for f in files]
        new_state = hashlib.sha256(
            json.dumps(mtimes).encode()
        ).hexdigest()[:16]
        
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    return state_fn
```

### 配置文件验证器

```python
def config_state(config_path: str):
    """配置文件验证器"""
    def state_fn(prev_state):
        path = Path(config_path)
        if not path.exists():
            return (None, False)
        
        # 读取配置并计算哈希
        config = json.loads(path.read_text())
        new_state = hashlib.sha256(
            json.dumps(config, sort_keys=True).encode()
        ).hexdigest()[:16]
        
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    return state_fn
```

### 数据库版本验证器

```python
def db_version_state(db_connection):
    """数据库版本验证器"""
    def state_fn(prev_state):
        # 查询数据库版本或最后更新时间
        cursor = db_connection.execute(
            "SELECT MAX(updated_at) FROM your_table"
        )
        new_state = cursor.fetchone()[0]
        
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    return state_fn
```

## 选择验证器的原则

### 1. 精确度 vs 性能

- **mtime**：快速但可能误判（文件被 touch）
- **content hash**：精确但需要读取文件
- **选择建议**：小文件用 content hash，大文件用 mtime

### 2. 单文件 vs 目录

- **单文件**：适合配置文件、单个数据源
- **目录**：适合知识库、代码仓库

### 3. 时间窗口

- **适用场景**：外部 API、定时刷新的数据
- **注意事项**：需要权衡新鲜度和性能

## 调试技巧

### 打印状态变化

```python
def debug_state(state_fn):
    """包装验证器以打印状态变化"""
    def wrapper(prev_state):
        new_state, memo_valid = state_fn(prev_state)
        print(f"[state] prev={prev_state}, new={new_state}, valid={memo_valid}")
        return (new_state, memo_valid)
    return wrapper

# 使用
@incremental(state_fn=debug_state(skill_wiki_state("my-skill")))
def my_function():
    pass
```

### 强制失效缓存

```python
def force_invalidate_state(state_fn):
    """强制失效缓存（用于测试）"""
    def wrapper(prev_state):
        new_state, _ = state_fn(prev_state)
        return (new_state, False)  # 总是返回 False
    return wrapper
```
