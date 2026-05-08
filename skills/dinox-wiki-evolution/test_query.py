#!/usr/bin/env python3
"""
Dinox LLM Wiki - Query 测试
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from query import query, navigate, retrieve, synthesize


def test_navigate():
    """测试 Navigate"""
    print("\n🧪 测试 Navigate")
    print("-" * 40)
    
    directions = navigate("什么是增量计算")
    print(f"方向: {directions}")
    
    assert len(directions) > 0, "应该有至少一个方向"
    print("✅ Navigate 测试通过")


def test_retrieve():
    """测试 Retrieve"""
    print("\n🧪 测试 Retrieve")
    print("-" * 40)
    
    results = retrieve("增量计算", ["concept"], max_results=5)
    print(f"检索结果: {len(results)} 个")
    
    for r in results[:3]:
        print(f"  - {r['title']} ({r['source']})")
    
    print("✅ Retrieve 测试通过")


def test_query_integration():
    """测试完整 Query 流程"""
    print("\n🧪 测试 Query 完整流程")
    print("-" * 40)
    
    result = query("什么是 LLM Wiki", max_results=3)
    
    print(f"问题: {result['question']}")
    print(f"方向: {result['directions']}")
    print(f"结果数: {len(result['results'])}")
    print(f"置信度: {result['answer']['confidence']}")
    
    print("\n答案预览:")
    print(result['answer']['text'][:200] + "...")
    
    print("✅ Query 完整流程测试通过")


def main():
    print("=" * 50)
    print("Dinox LLM Wiki - Query 测试套件")
    print("=" * 50)
    
    try:
        test_navigate()
        test_retrieve()
        test_query_integration()
        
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
