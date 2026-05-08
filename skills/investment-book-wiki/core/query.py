"""
查询器 - 查询知识库内容
"""
import re
from pathlib import Path


def query_by_keyword(wiki_path: Path, keyword: str) -> list:
    """
    按关键词查询
    
    Args:
        wiki_path: 知识库路径
        keyword: 关键词
    
    Returns:
        匹配的素材列表
    """
    materials_dir = wiki_path / "materials"
    results = []
    
    for material_file in materials_dir.glob("*.md"):
        with open(material_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键词是否在文件中
        if keyword.lower() in content.lower():
            # 提取元数据
            metadata = extract_metadata(content)
            results.append({
                "file": str(material_file.relative_to(wiki_path)),
                "title": metadata.get("title", "未命名"),
                "date": metadata.get("date", "未知"),
                "keywords": metadata.get("keywords", []),
                "section": metadata.get("linked_section", "未分类")
            })
    
    return results


def query_by_section(wiki_path: Path, section: str) -> list:
    """
    按分类查询
    
    Args:
        wiki_path: 知识库路径
        section: 分类编号
    
    Returns:
        该分类下的所有素材
    """
    materials_dir = wiki_path / "materials"
    results = []
    
    for material_file in materials_dir.glob("*.md"):
        with open(material_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否属于该分类
        if f"linked_section: \"{section}\"" in content:
            metadata = extract_metadata(content)
            results.append({
                "file": str(material_file.relative_to(wiki_path)),
                "title": metadata.get("title", "未命名"),
                "date": metadata.get("date", "未知"),
                "keywords": metadata.get("keywords", [])
            })
    
    return results


def extract_metadata(content: str) -> dict:
    """
    从素材文件中提取元数据
    
    Args:
        content: 文件内容
    
    Returns:
        元数据字典
    """
    metadata = {}
    
    # 提取 frontmatter
    match = re.search(r"---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return metadata
    
    frontmatter = match.group(1)
    
    # 解析字段
    for line in frontmatter.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()
            
            # 处理列表
            if value.startswith('[') and value.endswith(']'):
                value = eval(value)
            
            metadata[key] = value
    
    return metadata


def search_master(wiki_path: Path, query: str) -> list:
    """
    在 MASTER.md 中搜索
    
    Args:
        wiki_path: 知识库路径
        query: 搜索词
    
    Returns:
        匹配的章节列表
    """
    master_path = wiki_path / "MASTER.md"
    
    with open(master_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    results = []
    
    # 按章节分割
    sections = re.split(r'(#{5} \d+\.\d+(?:\.\d+)? .*?\n)', content)
    
    for i in range(1, len(sections), 2):
        section_title = sections[i].strip()
        section_content = sections[i+1] if i+1 < len(sections) else ""
        
        # 检查是否匹配
        if query.lower() in section_title.lower() or query.lower() in section_content.lower():
            # 提取分类编号
            section_id = re.search(r'\d+\.\d+(?:\.\d+)?', section_title).group()
            results.append({
                "section": section_id,
                "title": section_title.strip('#').strip(),
                "preview": section_content[:200] + "..." if len(section_content) > 200 else section_content
            })
    
    return results
