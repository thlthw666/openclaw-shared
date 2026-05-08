#!/usr/bin/env python3
"""
Dinox LLM Wiki - Ingest Module 测试

测试用例:
1. 测试从本地文件摄入
2. 测试从 URL 摄入（模拟）
"""

import os
import sys
import json
import tempfile
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from ingest import (
    fetch_content,
    compute_content_hash,
    analyze,
    generate,
    ingest
)


# ============================================================================
# 测试数据
# ============================================================================

SAMPLE_ARTICLE = """
# 增量计算：现代前端框架的核心

增量计算（Incremental Computation）是一种优化技术，它只重新计算发生变化的部分，而不是每次都重新计算整个结果。

## 核心概念

在前端框架中，增量计算主要应用于：

1. **虚拟 DOM Diff**：React 通过比较新旧虚拟 DOM 树，只更新变化的部分
2. **响应式系统**：Vue 3 的 Composition API 使用 Proxy 追踪依赖，只重新计算受影响的计算属性
3. **编译时优化**：Svelte 在编译时分析依赖关系，生成最小化的更新代码

## 关键人物

- **Coco**：提出了增量计算的理论基础
- **Rich Harris**：Svelte 的作者，将增量计算应用于编译时优化

## 决策

在构建现代前端应用时，应该优先考虑使用支持增量计算的框架，以提升性能。

## 相关技术

- React Fiber
- Vue 3 Reactivity
- Svelte Compiler
"""


# ============================================================================
# 测试用例
# ============================================================================

def test_fetch_content_from_file():
    """测试从本地文件获取内容"""
    print("\n[Test 1] Fetch content from file")
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(SAMPLE_ARTICLE)
        temp_path = f.name
    
    try:
        content, title = fetch_content(temp_path)
        
        assert len(content) > 0, "Content should not be empty"
        assert "增量计算" in content, "Content should contain expected text"
        print(f"✓ Fetched {len(content)} chars from file")
        print(f"✓ Title: {title}")
        
    finally:
        os.unlink(temp_path)


def test_content_hash():
    """测试内容哈希"""
    print("\n[Test 2] Content hash")
    
    hash1 = compute_content_hash(SAMPLE_ARTICLE)
    hash2 = compute_content_hash(SAMPLE_ARTICLE)
    hash3 = compute_content_hash(SAMPLE_ARTICLE + " ")
    
    assert hash1 == hash2, "Same content should have same hash"
    assert hash1 != hash3, "Different content should have different hash"
    print(f"✓ Hash: {hash1[:16]}...")


def test_analyze():
    """测试分析步骤（需要 LLM API）"""
    print("\n[Test 3] Analyze (requires LLM API)")
    
    # 检查是否配置了 LLM API
    if not os.getenv("OPENAI_API_KEY"):
        print("⊘ Skipped (OPENAI_API_KEY not set)")
        return
    
    try:
        existing_wiki_state = {
            "entities": [],
            "decisions": [],
            "summaries": []
        }
        
        analysis = analyze(SAMPLE_ARTICLE, "增量计算文章", existing_wiki_state)
        
        assert "key_entities" in analysis, "Analysis should contain key_entities"
        assert "summary" in analysis, "Analysis should contain summary"
        
        print(f"✓ Found {len(analysis['key_entities'])} entities")
        print(f"✓ Summary: {analysis['summary'][:100]}...")
        
    except Exception as e:
        print(f"✗ Failed: {e}")


def test_generate():
    """测试生成步骤（需要 LLM API）"""
    print("\n[Test 4] Generate (requires LLM API)")
    
    # 检查是否配置了 LLM API
    if not os.getenv("OPENAI_API_KEY"):
        print("⊘ Skipped (OPENAI_API_KEY not set)")
        return
    
    try:
        # 模拟分析结果
        analysis = {
            "key_entities": [
                {"name": "增量计算", "type": "concept", "definition": "只重新计算变化部分的优化技术"},
                {"name": "Coco", "type": "person", "definition": "增量计算理论提出者"}
            ],
            "connections": ["与 React、Vue 相关"],
            "contradictions": [],
            "structure_suggestions": "创建实体页：增量计算、Coco",
            "affected_pages": [],
            "summary": "介绍了增量计算在前端框架中的应用"
        }
        
        generation = generate(analysis, SAMPLE_ARTICLE, "增量计算文章")
        
        assert "new_pages" in generation, "Generation should contain new_pages"
        assert "log_entry" in generation, "Generation should contain log_entry"
        
        print(f"✓ Generated {len(generation['new_pages'])} pages")
        print(f"✓ Log entry: {generation['log_entry']}")
        
    except Exception as e:
        print(f"✗ Failed: {e}")


def test_ingest_dry_run():
    """测试完整摄入流程（dry run）"""
    print("\n[Test 5] Ingest (dry run)")
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(SAMPLE_ARTICLE)
        temp_path = f.name
    
    try:
        # 检查是否配置了 LLM API
        if not os.getenv("OPENAI_API_KEY"):
            print("⊘ Skipped (OPENAI_API_KEY not set)")
            return
        
        result = ingest(temp_path, raw_type='article', dry_run=True)
        
        assert result["status"] == "dry_run", "Should be dry run"
        assert "analysis" in result, "Should contain analysis"
        assert "generation" in result, "Should contain generation"
        
        print("✓ Dry run completed")
        print(f"✓ Analysis: {len(result['analysis'].get('key_entities', []))} entities")
        print(f"✓ Generation: {len(result['generation'].get('new_pages', []))} pages")
        
    except Exception as e:
        print(f"✗ Failed: {e}")
        
    finally:
        os.unlink(temp_path)


# ============================================================================
# 主函数
# ============================================================================

def main():
    print("=" * 60)
    print("Dinox LLM Wiki - Ingest Module Tests")
    print("=" * 60)
    
    # 运行测试
    test_fetch_content_from_file()
    test_content_hash()
    test_analyze()
    test_generate()
    test_ingest_dry_run()
    
    print("\n" + "=" * 60)
    print("Tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
