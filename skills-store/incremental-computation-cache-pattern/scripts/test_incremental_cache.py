#!/usr/bin/env python3
import time
from pathlib import Path
from incremental_cache import incremental, skill_wiki_state

# 示例 1: 简单增量函数(无状态验证)
@incremental()
def expensive_calculation(x, y):
    time.sleep(1)
    return x + y

# 示例 2: 带状态验证的增量函数
@incremental(state_fn=skill_wiki_state("tdx-main-formula-generator"))
def compile_skill_wiki(skill_name):
    wiki_dir = Path.home() / ".openclaw" / "skill-wiki" / skill_name
    if not wiki_dir.exists():
        return {"error": "wiki not found"}
    
    files = list(wiki_dir.rglob("*.md"))
    return {
        "compiled": True,
        "file_count": len(files)
    }

if __name__ == "__main__":
    print("=== 测试增量计算引擎 ===")
    
    # 测试 1: 简单增量
    print("\n[测试 1] 简单增量计算")
    result1 = expensive_calculation(1, 2)
    print(f"结果: {result1}")
    
    result2 = expensive_calculation(1, 2)
    print(f"结果: {result2}")
    
    # 测试 2: 带状态验证
    print("\n[测试 2] 技能知识库增量编译")
    result3 = compile_skill_wiki("tdx-main-formula-generator")
    print(f"结果: {result3}")
    
    result4 = compile_skill_wiki("tdx-main-formula-generator")
    print(f"结果: {result4}")