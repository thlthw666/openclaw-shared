#!/usr/bin/env python3
"""
Dinox LLM Wiki - Lint 测试
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lint import (
    check_contradictions,
    find_orphaned_pages,
    find_broken_links,
    find_missing_entities,
    lint,
    load_all_pages
)


def test_load_pages():
    """测试加载页面"""
    print("\n🧪 测试加载页面")
    print("-" * 40)
    
    pages = load_all_pages()
    print(f"加载页面数: {len(pages)}")
    
    for p in pages[:3]:
        print(f"  - {p['page_id']}")
    
    print("✅ 加载页面测试通过")


def test_orphaned_pages():
    """测试孤立页面检测"""
    print("\n🧪 测试孤立页面检测")
    print("-" * 40)
    
    orphaned = find_orphaned_pages()
    print(f"孤立页面: {len(orphaned)} 个")
    
    for p in orphaned[:5]:
        print(f"  - {p}")
    
    print("✅ 孤立页面检测测试通过")


def test_broken_links():
    """测试孤儿链接检测"""
    print("\n🧪 测试孤儿链接检测")
    print("-" * 40)
    
    broken = find_broken_links()
    print(f"孤儿链接: {len(broken)} 个")
    
    for b in broken[:5]:
        print(f"  - {b['source_page']} → {b['broken_link']}")
    
    print("✅ 孤儿链接检测测试通过")


def test_missing_entities():
    """测试缺失实体检测"""
    print("\n🧪 测试缺失实体检测")
    print("-" * 40)
    
    missing = find_missing_entities()
    print(f"缺失实体: {len(missing)} 个")
    
    for m in missing[:5]:
        print(f"  - {m['concept']} (出现 {m['mentioned_count']} 次)")
    
    print("✅ 缺失实体检测测试通过")


def test_lint_integration():
    """测试完整 Lint 流程"""
    print("\n🧪 测试 Lint 完整流程")
    print("-" * 40)
    
    result = lint()
    
    print(f"矛盾: {len(result['contradictions'])}")
    print(f"孤立页面: {len(result['orphaned_pages'])}")
    print(f"孤儿链接: {len(result['broken_links'])}")
    print(f"缺失实体: {len(result['missing_entities'])}")
    print(f"过时决策: {len(result['outdated_decisions'])}")
    print(f"需要人工判断: {len(result['human_review'])}")
    
    print("✅ Lint 完整流程测试通过")


def main():
    print("=" * 50)
    print("Dinox LLM Wiki - Lint 测试套件")
    print("=" * 50)
    
    try:
        test_load_pages()
        test_orphaned_pages()
        test_broken_links()
        test_missing_entities()
        test_lint_integration()
        
        print("\n" + "=" * 50)
        print("✅ 所有测试通过!")
        print("=" * 50)
        return 0
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
