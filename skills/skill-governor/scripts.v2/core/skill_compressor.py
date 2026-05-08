#!/usr/bin/env python3
"""
技能压缩引擎 (WO-S1-102)
目标: Token 开销减少 40-60%

基于 SKILL0 论文的上下文压缩思想，将完整技能文档压缩为紧凑格式，
保留核心信息（摘要 + 函数签名 + 示例），减少 Token 消耗。
"""

from typing import Dict, List, Optional, Tuple
from enum import Enum
import re
import json
from pathlib import Path


class CompressionMode(Enum):
    """压缩模式枚举"""
    SUMMARY = "summary"        # 摘要模式：只保留核心描述
    SIGNATURE = "signature"    # 签名模式：只保留函数签名
    EXAMPLES = "examples"      # 示例模式：只保留代码示例
    VISUAL = "visual"          # 视觉模式：转换为结构化表格/流程图


class SkillCompressor:
    """技能压缩引擎"""
    
    def __init__(self, target_compression_ratio: float = 0.5):
        """
        初始化压缩引擎
        
        Args:
            target_compression_ratio: 目标压缩率（0-1，越小压缩越多）
        """
        self.target_ratio = target_compression_ratio
        self.compression_stats = {
            "total_compressed": 0,
            "total_original_tokens": 0,
            "total_compressed_tokens": 0
        }
    
    def compress_skill(
        self, 
        content: str, 
        mode: CompressionMode = CompressionMode.SUMMARY
    ) -> str:
        """
        压缩技能内容
        
        Args:
            content: 原始技能内容
            mode: 压缩模式
            
        Returns:
            压缩后的内容
        """
        if mode == CompressionMode.SUMMARY:
            return self._compress_summary(content)
        elif mode == CompressionMode.SIGNATURE:
            return self._compress_signature(content)
        elif mode == CompressionMode.EXAMPLES:
            return self._compress_examples(content)
        elif mode == CompressionMode.VISUAL:
            return self._compress_visual(content)
        else:
            return content
    
    def _compress_summary(self, content: str) -> str:
        """
        摘要模式：提取核心描述
        
        保留：
        - 标题
        - 第一段描述
        - 关键参数说明
        """
        lines = content.split('\n')
        result = []
        
        # 提取标题
        for line in lines:
            if line.startswith('#'):
                result.append(line)
                break
        
        # 提取第一段描述（非空行）
        description_lines = []
        in_description = False
        for line in lines:
            if line.strip() and not line.startswith('#'):
                in_description = True
                description_lines.append(line)
            elif in_description and not line.strip():
                break
        
        if description_lines:
            result.append('\n'.join(description_lines[:3]))  # 最多 3 行
        
        # 提取关键参数（如果有）
        param_section = self._extract_section(content, ['参数', 'Parameters', 'Args'])
        if param_section:
            result.append('\n**关键参数**:')
            result.append(param_section[:200])  # 最多 200 字符
        
        return '\n\n'.join(result)
    
    def _compress_signature(self, content: str) -> str:
        """
        签名模式：提取函数签名
        
        保留：
        - 函数名
        - 参数列表
        - 返回值类型
        """
        result = []
        
        # 提取标题
        title = self._extract_title(content)
        if title:
            result.append(title)
        
        # 提取函数签名（Python/JavaScript）
        signatures = self._extract_signatures(content)
        if signatures:
            result.append('\n**函数签名**:')
            result.append('```')
            result.extend(signatures[:5])  # 最多 5 个签名
            result.append('```')
        
        return '\n'.join(result)
    
    def _compress_examples(self, content: str) -> str:
        """
        示例模式：提取代码示例
        
        保留：
        - 标题
        - 前 2 个代码示例
        """
        result = []
        
        # 提取标题
        title = self._extract_title(content)
        if title:
            result.append(title)
        
        # 提取代码块
        code_blocks = self._extract_code_blocks(content)
        if code_blocks:
            result.append('\n**示例**:')
            for i, block in enumerate(code_blocks[:2]):  # 最多 2 个示例
                result.append(f'\n示例 {i+1}:')
                result.append('```')
                result.append(block[:300])  # 每个示例最多 300 字符
                if len(block) > 300:
                    result.append('...')
                result.append('```')
        
        return '\n'.join(result)
    
    def _compress_visual(self, content: str) -> str:
        """
        视觉模式：转换为结构化表格
        
        保留：
        - 标题
        - 参数表格
        - 流程图（如果有）
        """
        result = []
        
        # 提取标题
        title = self._extract_title(content)
        if title:
            result.append(title)
        
        # 提取参数并转换为表格
        params = self._extract_parameters(content)
        if params:
            result.append('\n| 参数 | 类型 | 说明 |')
            result.append('|------|------|------|')
            for param in params[:5]:  # 最多 5 个参数
                result.append(f"| {param['name']} | {param['type']} | {param['desc'][:30]}... |")
        
        # 提取流程（如果有）
        workflow = self._extract_workflow(content)
        if workflow:
            result.append('\n**流程**:')
            result.append('```mermaid')
            result.append('graph LR')
            for i, step in enumerate(workflow[:5]):  # 最多 5 步
                result.append(f"  {chr(65+i)}[{step}]")
                if i < len(workflow) - 1:
                    result.append(f"  {chr(65+i)} --> {chr(65+i+1)}")
            result.append('```')
        
        return '\n'.join(result)
    
    def _extract_title(self, content: str) -> Optional[str]:
        """提取标题"""
        for line in content.split('\n'):
            if line.startswith('#'):
                return line.strip()
        return None
    
    def _extract_section(self, content: str, keywords: List[str]) -> Optional[str]:
        """提取指定章节"""
        lines = content.split('\n')
        section_lines = []
        in_section = False
        
        for line in lines:
            # 检查是否是目标章节
            if any(keyword in line for keyword in keywords):
                in_section = True
                continue
            
            # 如果在章节内
            if in_section:
                # 遇到新章节则停止
                if line.startswith('#'):
                    break
                section_lines.append(line)
        
        return '\n'.join(section_lines).strip() if section_lines else None
    
    def _extract_signatures(self, content: str) -> List[str]:
        """提取函数签名"""
        signatures = []
        
        # Python 函数签名
        python_pattern = r'def\s+\w+\([^)]*\)(?:\s*->\s*[^:]+)?:'
        signatures.extend(re.findall(python_pattern, content))
        
        # JavaScript 函数签名
        js_pattern = r'function\s+\w+\([^)]*\)'
        signatures.extend(re.findall(js_pattern, content))
        
        # 箭头函数
        arrow_pattern = r'const\s+\w+\s*=\s*\([^)]*\)\s*=>'
        signatures.extend(re.findall(arrow_pattern, content))
        
        return signatures
    
    def _extract_code_blocks(self, content: str) -> List[str]:
        """提取代码块"""
        code_blocks = []
        in_code_block = False
        current_block = []
        
        for line in content.split('\n'):
            if line.strip().startswith('```'):
                if in_code_block:
                    # 结束代码块
                    code_blocks.append('\n'.join(current_block))
                    current_block = []
                    in_code_block = False
                else:
                    # 开始代码块
                    in_code_block = True
            elif in_code_block:
                current_block.append(line)
        
        return code_blocks
    
    def _extract_parameters(self, content: str) -> List[Dict[str, str]]:
        """提取参数列表"""
        params = []
        
        # 简单的参数提取（基于常见格式）
        param_pattern = r'-\s*`?(\w+)`?\s*[:\(]?\s*([^:\n]+)?[:\)]?\s*[:-]?\s*(.+)?'
        
        param_section = self._extract_section(content, ['参数', 'Parameters', 'Args'])
        if param_section:
            for match in re.finditer(param_pattern, param_section):
                name = match.group(1)
                type_info = match.group(2) or 'any'
                desc = match.group(3) or ''
                
                params.append({
                    'name': name.strip(),
                    'type': type_info.strip(),
                    'desc': desc.strip()
                })
        
        return params
    
    def _extract_workflow(self, content: str) -> List[str]:
        """提取工作流步骤"""
        workflow = []
        
        # 查找编号列表
        numbered_pattern = r'^\d+\.\s+(.+)$'
        for line in content.split('\n'):
            match = re.match(numbered_pattern, line.strip())
            if match:
                workflow.append(match.group(1)[:30])  # 每步最多 30 字符
        
        return workflow
    
    def estimate_tokens(self, text: str) -> int:
        """
        估算 Token 数量（简化版）
        
        实际应该用 tiktoken，这里用简单的字符数估算
        中文：1 字符 ≈ 1.5 tokens
        英文：1 单词 ≈ 1.3 tokens
        """
        # 统计中文字符
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        # 统计英文单词
        english_words = len(re.findall(r'\b[a-zA-Z]+\b', text))
        # 统计其他字符
        other_chars = len(text) - chinese_chars - sum(len(w) for w in re.findall(r'\b[a-zA-Z]+\b', text))
        
        return int(chinese_chars * 1.5 + english_words * 1.3 + other_chars * 0.3)
    
    def get_compression_ratio(self, original: str, compressed: str) -> float:
        """
        计算压缩率
        
        Returns:
            压缩率（0-1，越小压缩越多）
        """
        original_tokens = self.estimate_tokens(original)
        compressed_tokens = self.estimate_tokens(compressed)
        
        if original_tokens == 0:
            return 1.0
        
        return compressed_tokens / original_tokens
    
    def compress_with_target_ratio(
        self, 
        content: str, 
        target_ratio: Optional[float] = None
    ) -> Tuple[str, float]:
        """
        按目标压缩率压缩
        
        Args:
            content: 原始内容
            target_ratio: 目标压缩率（None 则使用默认值）
            
        Returns:
            (压缩后内容, 实际压缩率)
        """
        target = target_ratio or self.target_ratio
        
        # 尝试不同压缩模式，找到最接近目标的
        modes = [
            CompressionMode.SUMMARY,
            CompressionMode.SIGNATURE,
            CompressionMode.EXAMPLES,
            CompressionMode.VISUAL
        ]
        
        best_result = content
        best_ratio = 1.0
        
        for mode in modes:
            compressed = self.compress_skill(content, mode)
            ratio = self.get_compression_ratio(content, compressed)
            
            # 如果接近目标且更好，则更新
            if abs(ratio - target) < abs(best_ratio - target):
                best_result = compressed
                best_ratio = ratio
        
        # 更新统计
        self.compression_stats["total_compressed"] += 1
        self.compression_stats["total_original_tokens"] += self.estimate_tokens(content)
        self.compression_stats["total_compressed_tokens"] += self.estimate_tokens(best_result)
        
        return best_result, best_ratio
    
    def get_stats(self) -> Dict:
        """获取压缩统计"""
        if self.compression_stats["total_original_tokens"] == 0:
            avg_ratio = 0.0
        else:
            avg_ratio = (
                self.compression_stats["total_compressed_tokens"] / 
                self.compression_stats["total_original_tokens"]
            )
        
        return {
            **self.compression_stats,
            "average_compression_ratio": avg_ratio,
            "token_savings": (
                self.compression_stats["total_original_tokens"] - 
                self.compression_stats["total_compressed_tokens"]
            )
        }


# 全局单例
_global_compressor: Optional[SkillCompressor] = None

def get_global_compressor() -> SkillCompressor:
    """获取全局压缩器"""
    global _global_compressor
    if _global_compressor is None:
        _global_compressor = SkillCompressor()
    return _global_compressor


if __name__ == "__main__":
    # 测试代码
    compressor = SkillCompressor(target_compression_ratio=0.4)
    
    # 测试内容
    test_content = """
# 技能压缩引擎

这是一个用于压缩技能文档的工具，可以将完整的技能文档压缩为紧凑格式。

## 参数

- `content` (str): 原始技能内容
- `mode` (CompressionMode): 压缩模式
- `target_ratio` (float): 目标压缩率

## 示例

```python
compressor = SkillCompressor()
compressed = compressor.compress_skill(content, CompressionMode.SUMMARY)
```

## 工作流程

1. 解析原始内容
2. 提取核心信息
3. 应用压缩算法
4. 返回压缩结果
"""
    
    print("技能压缩引擎测试")
    print("=" * 60)
    
    # 测试各种压缩模式
    modes = [
        CompressionMode.SUMMARY,
        CompressionMode.SIGNATURE,
        CompressionMode.EXAMPLES,
        CompressionMode.VISUAL
    ]
    
    for mode in modes:
        compressed = compressor.compress_skill(test_content, mode)
        ratio = compressor.get_compression_ratio(test_content, compressed)
        
        print(f"\n{mode.value.upper()} 模式:")
        print(f"压缩率: {ratio:.2%}")
        print(f"原始 Tokens: {compressor.estimate_tokens(test_content)}")
        print(f"压缩后 Tokens: {compressor.estimate_tokens(compressed)}")
        print(f"\n压缩结果:\n{compressed[:200]}...")
    
    # 测试自适应压缩
    print("\n\n自适应压缩（目标 40%）:")
    compressed, ratio = compressor.compress_with_target_ratio(test_content, 0.4)
    print(f"实际压缩率: {ratio:.2%}")
    print(f"\n结果:\n{compressed}")
    
    # 显示统计
    print("\n\n压缩统计:")
    stats = compressor.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
