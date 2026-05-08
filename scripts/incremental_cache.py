#!/usr/bin/env python3
"""
简化版增量计算引擎 - CocoIndex 的核心思想 Python 实现

核心设计：
1. 缓存键 = hash(函数源码 AST) + hash(输入参数)
2. 状态验证 = __coco_memo_state__(prev) → (new_state, can_reuse)
3. 装饰器自动管理缓存生命周期

基于 CocoIndex 源码: https://github.com/cocoindex-io/cocoindex
"""

import ast
import functools
import hashlib
import inspect
import json
import os
import pickle
import time
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar
from dataclasses import dataclass

# ============================================================================
# 核心组件
# ============================================================================

class NON_EXISTENCE:
    """哨兵值：表示状态不存在（首次调用）"""
    pass

@dataclass
class MemoStateOutcome:
    """状态验证结果"""
    state: Any           # 新状态
    memo_valid: bool    # 是否可以复用缓存

# ============================================================================
# 缓存管理器
# ============================================================================

class IncrementalCache:
    """增量缓存管理器"""
    
    def __init__(self, cache_dir: str = None):
        self.cache_dir = Path(cache_dir) if cache_dir else Path.home() / ".openclaw" / ".incremental_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.memory_cache = {}  # 内存缓存
    
    def _get_cache_path(self, memo_key: str) -> Path:
        """获取缓存文件路径"""
        return self.cache_dir / f"{memo_key}.json"
    
    def get(self, memo_key: str) -> Optional[Any]:
        """获取缓存"""
        # 先查内存
        if memo_key in self.memory_cache:
            return self.memory_cache[memo_key]
        
        # 再查磁盘
        cache_path = self._get_cache_path(memo_key)
        if cache_path.exists():
            try:
                with open(cache_path, 'r') as f:
                    data = json.load(f)
                self.memory_cache[memo_key] = data['result']
                return data['result']
            except Exception:
                return None
        
        return None
    
    def set(self, memo_key: str, result: Any, state: Any):
        """设置缓存"""
        cache_path = self._get_cache_path(memo_key)
        
        # 保存到磁盘
        with open(cache_path, 'w') as f:
            json.dump({
                'result': result,
                'state': state,
                'memo_key': memo_key
            }, f)
        
        # 保存到内存
        self.memory_cache[memo_key] = result
    
    def invalidate(self, memo_key: str):
        """使缓存失效"""
        if memo_key in self.memory_cache:
            del self.memory_cache[memo_key]
        
        cache_path = self._get_cache_path(memo_key)
        if cache_path.exists():
            cache_path.unlink()
    
    def clear(self):
        """清空所有缓存"""
        self.memory_cache.clear()
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()

# 全局缓存实例
_global_cache = IncrementalCache()

# ============================================================================
# 指纹计算
# ============================================================================

def fingerprint_function(fn: Callable) -> str:
    """计算函数的稳定指纹（基于 AST）"""
    try:
        source = inspect.getsource(fn)
        tree = ast.parse(source)
        
        # 移除装饰器和文档字符串
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                node.decorator_list = []
                if node.body and isinstance(node.body[0], ast.Expr):
                    if isinstance(node.body[0].value, (ast.Constant, ast.Str)):
                        node.body.pop(0)
        
        canonical = ast.dump(tree, include_attributes=False)
        payload = f"{fn.__module__}.{fn.__qualname__}\n{canonical}"
        
    except (OSError, SyntaxError):
        # 回退到 bytecode hash
        payload = f"{fn.__module__}.{fn.__qualname__}\n{fn.__code__.co_code.hex()}"
    
    return hashlib.sha256(payload.encode()).hexdigest()

def fingerprint_args(args, kwargs) -> str:
    """计算参数的稳定指纹"""
    try:
        # 规范化参数
        normalized = {
            'args': args,
            'kwargs': sorted(kwargs.items()) if kwargs else []
        }
        # 尝试 pickle，失败则用字符串
        try:
            payload = pickle.dumps(normalized)
        except Exception:
            payload = str(args).encode() + str(kwargs).encode()
    except Exception:
        payload = str(args).encode() + str(kwargs).encode()
    
    return hashlib.sha256(payload).hexdigest()

def compute_memo_key(fn: Callable, args, kwargs) -> str:
    """计算完整的缓存键"""
    fn_fp = fingerprint_function(fn)
    args_fp = fingerprint_args(args, kwargs)
    return f"{fn_fp}:{args_fp}"

# ============================================================================
# 内置状态验证器
# ============================================================================

def file_mtime_state(path: str):
    """文件 mtime 状态验证器"""
    def get_state(prev):
        if not os.path.exists(path):
            return MemoStateOutcome(state=None, memo_valid=(prev is None or prev is NON_EXISTENCE))
        current = os.path.getmtime(path)
        if isinstance(prev, type(None)) or prev is NON_EXISTENCE:
            return MemoStateOutcome(state=current, memo_valid=False)
        return MemoStateOutcome(state=current, memo_valid=(current == prev))
    return get_state

def content_hash_state(content: str):
    """内容 hash 状态验证器"""
    def get_state(prev):
        current = hashlib.sha256(content.encode()).hexdigest()
        if isinstance(prev, type(None)) or prev is NON_EXISTENCE:
            return MemoStateOutcome(state=current, memo_valid=False)
        return MemoStateOutcome(state=current, memo_valid=(current == prev))
    return get_state

def json_file_state(path: str):
    """JSON 文件状态验证器"""
    def get_state(prev):
        if not os.path.exists(path):
            return MemoStateOutcome(state=None, memo_valid=(prev is None or prev is NON_EXISTENCE))
        with open(path, 'r') as f:
            content = f.read()
        current = hashlib.sha256(content.encode()).hexdigest()
        if isinstance(prev, type(None)) or prev is NON_EXISTENCE:
            return MemoStateOutcome(state=current, memo_valid=False)
        return MemoStateOutcome(state=current, memo_valid=(current == prev))
    return get_state

def dir_mtime_state(dir_path: str):
    """目录 mtime 状态验证器（目录中任何文件变化都会触发）"""
    def get_state(prev):
        if not os.path.exists(dir_path):
            return MemoStateOutcome(state=None, memo_valid=(prev is None or prev is NON_EXISTENCE))
        
        # 计算所有文件的 mtime hash
        files_mtimes = []
        for root, dirs, files in os.walk(dir_path):
            for f in sorted(files):
                fpath = os.path.join(root, f)
                try:
                    mtime = os.path.getmtime(fpath)
                    files_mtimes.append((fpath, mtime))
                except OSError:
                    pass
        
        current = hashlib.sha256(str(files_mtimes).encode()).hexdigest()
        
        if isinstance(prev, type(None)) or prev is NON_EXISTENCE:
            return MemoStateOutcome(state=current, memo_valid=False)
        return MemoStateOutcome(state=current, memo_valid=(current == prev))
    
    return get_state

def skill_wiki_state(skill_name: str):
    """技能 wiki 目录状态验证器"""
    skill_dir = Path.home() / ".openclaw" / "skills" / skill_name / "wiki"
    return dir_mtime_state(str(skill_dir))

# ============================================================================
# 增量计算装饰器
# ============================================================================

def incremental(
    state_fn: Callable[[Any], MemoStateOutcome] = None,
    cache: IncrementalCache = None,
    verbose: bool = False
):
    """
    增量计算装饰器
    
    用法:
    ```python
    # 基础用法（自动缓存）
    @incremental
    def process_file(path):
        with open(path) as f:
            return f.read().upper()
    
    # 带状态验证（文件 mtime 变化时重算）
    @incremental(state_fn=file_mtime_state("/path/to/file"))
    def read_file():
        with open("/path/to/file") as f:
            return f.read()
    
    # 带自定义缓存
    my_cache = IncrementalCache("/tmp/my_cache")
    @incremental(cache=my_cache)
    def heavy_computation(x):
        return x * x
    ```
    """
    def decorator(fn: Callable) -> Callable:
        fn_fp = fingerprint_function(fn)
        cache_instance = cache or _global_cache
        
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            # 1. 计算缓存键
            memo_key = f"{fn_fp}:{fingerprint_args(args, kwargs)}"
            
            # 2. 如果有状态验证器，检查状态
            current_state = None
            can_reuse = False
            
            if state_fn:
                # 获取上次状态
                cache_path = cache_instance._get_cache_path(memo_key)
                prev_state = None
                if cache_path.exists():
                    try:
                        with open(cache_path, 'r') as f:
                            prev_state = json.load(f).get('state')
                    except Exception:
                        pass
                
                # 验证状态
                outcome = state_fn(prev_state)
                current_state = outcome.state
                can_reuse = outcome.memo_valid
            
            # 3. 检查缓存
            if can_reuse:
                cached_result = cache_instance.get(memo_key)
                if cached_result is not None:
                    if verbose:
                        print(f"[incremental] ✅ 缓存命中: {fn.__qualname__}")
                    return cached_result
            
            # 4. 执行函数
            if verbose:
                print(f"[incremental] 🔄 执行: {fn.__qualname__}")
            result = fn(*args, **kwargs)
            
            # 5. 保存缓存
            cache_instance.set(memo_key, result, current_state)
            
            return result
        
        # 添加缓存管理方法
        wrapper.cache = cache_instance
        wrapper.memo_key = lambda *args, **kwargs: f"{fn_fp}:{fingerprint_args(args, kwargs)}"
        wrapper.invalidate = lambda *args, **kwargs: cache_instance.invalidate(
            f"{fn_fp}:{fingerprint_args(args, kwargs)}"
        )
        wrapper.clear_cache = lambda: cache_instance.clear()
        
        return wrapper
    
    return decorator

# ============================================================================
# 示例和测试
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("增量计算引擎测试")
    print("=" * 60)
    
    # 示例 1: 基础用法
    print("\n[示例 1] 基础用法")
    
    @incremental(verbose=True)
    def expensive_calculation(x):
        print(f"  → 执行计算: {x}")
        time.sleep(0.1)  # 模拟耗时操作
        return x * x * x
    
    print("首次调用:")
    result1 = expensive_calculation(5)
    print(f"结果: {result1}")
    
    print("\n第二次调用（相同参数）:")
    result2 = expensive_calculation(5)
    print(f"结果: {result2}")
    
    print("\n不同参数:")
    result3 = expensive_calculation(6)
    print(f"结果: {result3}")
    
    # 示例 2: 带文件状态验证
    print("\n" + "=" * 60)
    print("[示例 2] 文件状态验证")
    
    test_file = "/tmp/test_incremental.txt"
    
    @incremental(state_fn=file_mtime_state(test_file), verbose=True)
    def read_test_file():
        print("  → 读取文件...")
        with open(test_file) as f:
            return f.read()
    
    # 创建测试文件
    with open(test_file, 'w') as f:
        f.write("Hello")
    
    print("首次读取文件:")
    content1 = read_test_file()
    print(f"内容: {content1}")
    
    print("\n第二次读取文件（文件未变）:")
    content2 = read_test_file()
    print(f"内容: {content2}")
    
    print("\n修改文件后读取:")
    time.sleep(0.1)
    with open(test_file, 'w') as f:
        f.write("World")
    content3 = read_test_file()
    print(f"内容: {content3}")
    
    # 示例 3: 技能 wiki 增量处理
    print("\n" + "=" * 60)
    print("[示例 3] 技能 wiki 增量处理")
    
    skill_name = "skill-wiki-evolver"
    skill_dir = Path.home() / ".openclaw" / "skills" / skill_name / "wiki"
    
    if skill_dir.exists():
        @incremental(state_fn=skill_wiki_state(skill_name), verbose=True)
        def compile_skill_wiki():
            """编译技能 wiki（假设很耗时）"""
            print("  → 编译 wiki...")
            # 统计 wiki 中的文件数
            files = list(skill_dir.rglob("*"))
            return {"compiled": True, "file_count": len(files), "timestamp": time.time()}
        
        print("首次编译:")
        result1 = compile_skill_wiki()
        print(f"结果: {result1}")
        
        print("\n第二次编译（wiki 未变）:")
        result2 = compile_skill_wiki()
        print(f"结果: {result2}")
    else:
        print(f"⚠️ 技能目录不存在: {skill_dir}")
    
    # 示例 4: 批量增量处理
    print("\n" + "=" * 60)
    print("[示例 4] 批量增量处理")
    
    articles = [f"/tmp/article_{i}.txt" for i in range(3)]
    
    # 创建测试文件
    for path in articles:
        with open(path, 'w') as f:
            f.write(f"内容: {path}")
    
    @incremental(state_fn=file_mtime_state(articles[0]), verbose=True)
    def process_article(article_path):
        """处理单篇文章"""
        print(f"  → 处理: {article_path}")
        with open(article_path) as f:
            return f.read().upper()
    
    print("处理文章 0:")
    result1 = process_article(articles[0])
    print(f"结果: {result1}")
    
    print("\n再次处理文章 0（未变）:")
    result2 = process_article(articles[0])
    print(f"结果: {result2}")
    
    # 修改后处理
    print("\n修改文章 0 后处理:")
    time.sleep(0.1)
    with open(articles[0], 'w') as f:
        f.write("修改后的内容")
    result3 = process_article(articles[0])
    print(f"结果: {result3}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
