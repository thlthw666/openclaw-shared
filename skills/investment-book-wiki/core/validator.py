"""
验证器 - 验证 MECE 原则
"""
import re
from pathlib import Path


def validate_mece(schema_path: Path) -> dict:
    """
    验证分类结构是否符合 MECE 原则
    
    Args:
        schema_path: SCHEMA.md 文件路径
    
    Returns:
        {
            "mutually_exclusive": bool,
            "collectively_exhaustive": bool,
            "issues": [...]
        }
    """
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema = f.read()
    
    issues = []
    
    # 提取所有分类
    layers = extract_layers(schema)
    
    # 检查互斥性
    for layer_name, categories in layers.items():
        if has_overlap(categories):
            issues.append(f"层级 {layer_name} 存在重叠分类")
    
    # 检查完整性
    for layer_name, categories in layers.items():
        if not has_other_category(categories):
            issues.append(f"层级 {layer_name} 缺少'其他'兜底分类")
    
    return {
        "mutually_exclusive": len([i for i in issues if "重叠" in i]) == 0,
        "collectively_exhaustive": len([i for i in issues if "缺少" in i]) == 0,
        "issues": issues
    }


def extract_layers(schema: str) -> dict:
    """
    从 SCHEMA.md 中提取所有层级的分类
    
    Args:
        schema: SCHEMA.md 内容
    
    Returns:
        {
            "第 1 层": ["SMC 聪明钱策略", "资金策略", ...],
            "第 2 层": ["市场结构", "订单块理论", ...],
            ...
        }
    """
    layers = {}
    current_layer = None
    
    lines = schema.split('\n')
    for line in lines:
        # 识别层级标题
        if line.startswith("## 第") and "层分类" in line:
            current_layer = line.strip('#').strip()
            layers[current_layer] = []
        
        # 提取分类
        elif current_layer and re.match(r'^\d+\.', line.strip()):
            category = line.strip().split(' ', 1)[1] if ' ' in line else line.strip()
            layers[current_layer].append(category)
    
    return layers


def has_overlap(categories: list) -> bool:
    """
    检查分类是否有重叠（简化版）
    
    Args:
        categories: 分类列表
    
    Returns:
        是否有重叠
    """
    # 简化版：检查是否有相同的关键词
    keywords = []
    for category in categories:
        words = category.split()
        keywords.extend(words)
    
    # 检查重复（排除"其他"）
    keywords = [k for k in keywords if k != "其他"]
    return len(keywords) != len(set(keywords))


def has_other_category(categories: list) -> bool:
    """
    检查是否有"其他"兜底分类
    
    Args:
        categories: 分类列表
    
    Returns:
        是否有"其他"分类
    """
    return any("其他" in cat for cat in categories)
