"""
链接器 - 管理双向链接
"""
import re
from pathlib import Path


def update_backlinks(wiki_path: Path, material_path: str, section: str):
    """
    更新素材文件的反向链接
    
    Args:
        wiki_path: 知识库路径
        material_path: 素材文件路径
        section: 分类编号
    """
    full_path = wiki_path / material_path
    
    # 读取素材文件
    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已有反向链接
    if "**引用位置**：" in content:
        return
    
    # 添加反向链接
    backlink = f"\n\n---\n\n**引用位置**：[MASTER.md § {section}](../MASTER.md#{section.replace('.', '')})\n"
    content += backlink
    
    # 写回文件
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)


def find_related_materials(wiki_path: Path, section: str) -> list:
    """
    查找相关素材
    
    Args:
        wiki_path: 知识库路径
        section: 分类编号
    
    Returns:
        相关素材文件路径列表
    """
    materials_dir = wiki_path / "materials"
    related = []
    
    for material_file in materials_dir.glob("*.md"):
        with open(material_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否链接到该分类
        if f"linked_section: \"{section}\"" in content:
            related.append(str(material_file.relative_to(wiki_path)))
    
    return related
