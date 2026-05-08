import hashlib
import json
import inspect
from pathlib import Path
from typing import Callable, Any, Optional

CACHE_DIR = Path.home() / ".openclaw" / ".cache" / "incremental"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def incremental(state_fn: Optional[Callable] = None):
    """增量计算装饰器 (CocoIndex 简化版)
    
    Args:
        state_fn: 状态验证函数,签名为 (prev_state) -> (new_state, memo_valid)
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs) -> Any:
            # 1. 计算缓存键
            code_hash = hashlib.sha256(
                inspect.getsource(func).encode()
            ).hexdigest()[:16]
            
            input_data = {"args": args, "kwargs": kwargs}
            input_hash = hashlib.sha256(
                json.dumps(input_data, sort_keys=True, default=str).encode()
            ).hexdigest()[:16]
            
            cache_key = f"{func.__name__}_{code_hash}_{input_hash}"
            cache_file = CACHE_DIR / f"{cache_key}.json"
            
            # 2. 状态验证
            if state_fn and cache_file.exists():
                cached = json.loads(cache_file.read_text())
                prev_state = cached.get("state")
                new_state, memo_valid = state_fn(prev_state)
                
                if memo_valid:
                    print(f"[incremental] ✅ 缓存命中: {func.__name__}")
                    return cached["result"]
                else:
                    print(f"[incremental] 🔄 状态变化,重新计算: {func.__name__}")
            
            # 3. 执行函数
            if not cache_file.exists():
                print(f"[incremental] 🔄 首次执行: {func.__name__}")
            
            result = func(*args, **kwargs)
            
            # 4. 保存缓存
            cache_data = {"result": result}
            if state_fn:
                new_state, _ = state_fn(None)
                cache_data["state"] = new_state
            
            cache_file.write_text(json.dumps(cache_data, indent=2, default=str))
            return result
        
        return wrapper
    return decorator

def skill_wiki_state(skill_name: str):
    """技能知识库状态验证器
    
    通过计算所有文件的 mtime 哈希来判断是否有变化
    """
    def state_fn(prev_state):
        wiki_dir = Path.home() / ".openclaw" / "skill-wiki" / skill_name
        if not wiki_dir.exists():
            return (None, False)
        
        # 计算所有文件的 mtime 哈希
        files = sorted(wiki_dir.rglob("*.md"))
        mtimes = [f.stat().st_mtime for f in files]
        new_state = hashlib.sha256(
            json.dumps(mtimes).encode()
        ).hexdigest()[:16]
        
        memo_valid = (new_state == prev_state) if prev_state else False
        return (new_state, memo_valid)
    
    return state_fn