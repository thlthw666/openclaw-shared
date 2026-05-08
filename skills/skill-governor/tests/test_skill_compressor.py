#!/usr/bin/env python3
"""
技能压缩引擎单元测试 (WO-S1-102)
"""

import unittest
import sys
from pathlib import Path

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from core.skill_compressor import (
    SkillCompressor,
    CompressionMode,
    get_global_compressor
)


class TestSkillCompressor(unittest.TestCase):
    """技能压缩引擎测试"""
    
    def setUp(self):
        """测试前准备"""
        self.compressor = SkillCompressor(target_compression_ratio=0.5)
        
        # 测试内容
        self.test_content = """
# 技能压缩引擎

这是一个用于压缩技能文档的工具，可以将完整的技能文档压缩为紧凑格式。
支持多种压缩模式，包括摘要、签名、示例和视觉模式。

## 参数

- `content` (str): 原始技能内容
- `mode` (CompressionMode): 压缩模式，可选值：summary/signature/examples/visual
- `target_ratio` (float): 目标压缩率，范围 0-1

## 示例

```python
compressor = SkillCompressor()
compressed = compressor.compress_skill(content, CompressionMode.SUMMARY)
print(compressed)
```

```python
# 自适应压缩
compressed, ratio = compressor.compress_with_target_ratio(content, 0.4)
print(f"压缩率: {ratio:.2%}")
```

## 工作流程

1. 解析原始内容
2. 提取核心信息
3. 应用压缩算法
4. 返回压缩结果
5. 更新统计信息
"""
    
    def test_compress_summary(self):
        """测试摘要模式压缩"""
        compressed = self.compressor.compress_skill(
            self.test_content, 
            CompressionMode.SUMMARY
        )
        
        self.assertIsInstance(compressed, str)
        self.assertGreater(len(compressed), 0)
        self.assertIn("技能压缩引擎", compressed)
        
        # 验证压缩效果
        ratio = self.compressor.get_compression_ratio(self.test_content, compressed)
        self.assertLess(ratio, 1.0)
    
    def test_compress_signature(self):
        """测试签名模式压缩"""
        compressed = self.compressor.compress_skill(
            self.test_content, 
            CompressionMode.SIGNATURE
        )
        
        self.assertIsInstance(compressed, str)
        self.assertGreater(len(compressed), 0)
        
        # 签名模式应该更短
        ratio = self.compressor.get_compression_ratio(self.test_content, compressed)
        self.assertLess(ratio, 0.8)
    
    def test_compress_examples(self):
        """测试示例模式压缩"""
        compressed = self.compressor.compress_skill(
            self.test_content, 
            CompressionMode.EXAMPLES
        )
        
        self.assertIsInstance(compressed, str)
        self.assertGreater(len(compressed), 0)
        self.assertIn("示例", compressed)
    
    def test_compress_visual(self):
        """测试视觉模式压缩"""
        compressed = self.compressor.compress_skill(
            self.test_content, 
            CompressionMode.VISUAL
        )
        
        self.assertIsInstance(compressed, str)
        self.assertGreater(len(compressed), 0)
    
    def test_estimate_tokens(self):
        """测试 Token 估算"""
        text = "Hello world 你好世界"
        tokens = self.compressor.estimate_tokens(text)
        
        self.assertIsInstance(tokens, int)
        self.assertGreater(tokens, 0)
    
    def test_get_compression_ratio(self):
        """测试压缩率计算"""
        original = "这是一段很长的文本" * 10
        compressed = "这是一段很长的文本"
        
        ratio = self.compressor.get_compression_ratio(original, compressed)
        
        self.assertIsInstance(ratio, float)
        self.assertGreater(ratio, 0)
        self.assertLess(ratio, 1.0)
        self.assertAlmostEqual(ratio, 0.1, delta=0.05)
    
    def test_compress_with_target_ratio(self):
        """测试按目标压缩率压缩"""
        compressed, ratio = self.compressor.compress_with_target_ratio(
            self.test_content, 
            0.4
        )
        
        self.assertIsInstance(compressed, str)
        self.assertIsInstance(ratio, float)
        self.assertGreater(len(compressed), 0)
        self.assertLess(ratio, 1.0)
    
    def test_compression_ratio_target_40(self):
        """测试压缩率达到 40% 目标"""
        compressed, ratio = self.compressor.compress_with_target_ratio(
            self.test_content, 
            0.4
        )
        
        # 压缩率应该接近 40%（允许 ±20% 误差）
        self.assertLess(ratio, 0.6)
    
    def test_compression_ratio_target_60(self):
        """测试压缩率达到 60% 目标"""
        compressed, ratio = self.compressor.compress_with_target_ratio(
            self.test_content, 
            0.6
        )
        
        # 压缩率应该接近 60%（允许 ±20% 误差）
        self.assertLess(ratio, 0.8)
    
    def test_get_stats(self):
        """测试获取压缩统计"""
        # 执行几次压缩
        for _ in range(3):
            self.compressor.compress_with_target_ratio(self.test_content, 0.5)
        
        stats = self.compressor.get_stats()
        
        self.assertIsInstance(stats, dict)
        self.assertIn("total_compressed", stats)
        self.assertIn("total_original_tokens", stats)
        self.assertIn("total_compressed_tokens", stats)
        self.assertIn("average_compression_ratio", stats)
        self.assertIn("token_savings", stats)
        
        self.assertEqual(stats["total_compressed"], 3)
        self.assertGreater(stats["total_original_tokens"], 0)
        self.assertGreater(stats["total_compressed_tokens"], 0)
        self.assertGreater(stats["token_savings"], 0)
    
    def test_extract_title(self):
        """测试提取标题"""
        title = self.compressor._extract_title(self.test_content)
        
        self.assertIsNotNone(title)
        self.assertIn("技能压缩引擎", title)
    
    def test_extract_code_blocks(self):
        """测试提取代码块"""
        code_blocks = self.compressor._extract_code_blocks(self.test_content)
        
        self.assertIsInstance(code_blocks, list)
        self.assertGreater(len(code_blocks), 0)
        self.assertIn("compressor", code_blocks[0])
    
    def test_extract_parameters(self):
        """测试提取参数"""
        params = self.compressor._extract_parameters(self.test_content)
        
        self.assertIsInstance(params, list)
        self.assertGreater(len(params), 0)
        
        # 验证参数结构
        for param in params:
            self.assertIn("name", param)
            self.assertIn("type", param)
            self.assertIn("desc", param)
    
    def test_global_compressor_singleton(self):
        """测试全局单例"""
        comp1 = get_global_compressor()
        comp2 = get_global_compressor()
        self.assertIs(comp1, comp2)
    
    def test_empty_content(self):
        """测试空内容"""
        compressed = self.compressor.compress_skill("", CompressionMode.SUMMARY)
        self.assertEqual(compressed, "")


def run_tests():
    """运行所有测试"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSkillCompressor)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful(), len(result.failures), len(result.errors)


if __name__ == "__main__":
    success, failures, errors = run_tests()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 所有测试通过")
    else:
        print(f"❌ 测试失败: {failures} 个失败, {errors} 个错误")
    print("=" * 60)
    
    sys.exit(0 if success else 1)
