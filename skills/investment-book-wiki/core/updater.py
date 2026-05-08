"""
更新器 - 更新 MASTER.md 和生成素材文件
"""
import re
from pathlib import Path
from datetime import datetime


def add_material(wiki_path: Path, content: str, section: str, image_path: str = None) -> str:
    """
    生成素材文件
    
    Args:
        wiki_path: 知识库路径
        content: 内容
        section: 分类编号
        image_path: 图片路径（可选）
    
    Returns:
        素材文件路径
    """
    from core.classifier import extract_keywords
    
    # 提取关键词
    keywords = extract_keywords(content)
    keyword = keywords[0] if keywords else "未分类"
    
    # 生成文件名
    today = datetime.now().strftime("%Y-%m-%d")
    filename = f"{today}-{keyword}.md"
    material_path = wiki_path / "materials" / filename
    
    # 检查文件是否已存在
    if material_path.exists():
        # 追加版本号
        counter = 2
        while material_path.exists():
            filename = f"{today}-{keyword}-v{counter}.md"
            material_path = wiki_path / "materials" / filename
            counter += 1
    
    # 生成素材内容
    material_content = f"""---
title: {keyword}
date: {today}
keywords: {keywords}
linked_section: "{section}"
source: 用户输入
---

# {keyword}

{content}

---

**引用位置**：[MASTER.md § {section}](../MASTER.md#{section.replace('.', '')})
"""
    
    # 写入文件
    with open(material_path, 'w', encoding='utf-8') as f:
        f.write(material_content)
    
    # 如果有图片，复制到 images/
    if image_path:
        import shutil
        image_filename = f"{today}-{Path(image_path).name}"
        image_dest = wiki_path / "materials" / "images" / image_filename
        shutil.copy(image_path, image_dest)
    
    return str(material_path.relative_to(wiki_path))


def update_master(wiki_path: Path, section: str, content: str, material_path: str):
    """
    更新 MASTER.md，插入新要点
    
    Args:
        wiki_path: 知识库路径
        section: 分类编号
        content: 要点内容
        material_path: 素材文件路径
    """
    master_path = wiki_path / "MASTER.md"
    
    # 读取 MASTER.md
    with open(master_path, 'r', encoding='utf-8') as f:
        master = f.read()
    
    # 定位插入位置
    section_pattern = rf"(#{{{5}}} {section.replace('.', r'\.')}.*?\n\n\*\*核心要点\*\*：\n)"
    match = re.search(section_pattern, master, re.DOTALL)
    
    if not match:
        print(f"⚠️ 警告：未找到分类 {section}，跳过更新")
        return
    
    insert_pos = match.end()
    
    # 生成新要点
    summary = content[:50] + "..." if len(content) > 50 else content
    bullet = f"- {summary} [[→ 素材]({material_path})]\n"
    
    # 检查冲突
    existing_content = master[match.start():match.end() + 500]
    if detect_conflict(existing_content, content):
        # 标记冲突
        bullet = f"- ⚠️ **冲突信息**：\n  - 新：{summary} [[→ 素材]({material_path})]\n"
        print("⚠️ 检测到冲突信息，已标记")
    
    # 插入要点
    master = master[:insert_pos] + bullet + master[insert_pos:]
    
    # 更新元数据
    master = update_metadata(master)
    
    # 更新索引
    master = update_index(master, material_path, section)
    
    # 写回文件
    with open(master_path, 'w', encoding='utf-8') as f:
        f.write(master)


def detect_conflict(existing: str, new_content: str) -> bool:
    """
    检测内容冲突（简化版）
    
    Args:
        existing: 现有内容
        new_content: 新内容
    
    Returns:
        是否冲突
    """
    # 简化版：检查是否有相反的关键词
    conflict_pairs = [
        ("延续", "反转"),
        ("上涨", "下跌"),
        ("买入", "卖出"),
        ("看多", "看空"),
    ]
    
    for word1, word2 in conflict_pairs:
        if (word1 in existing and word2 in new_content) or \
           (word2 in existing and word1 in new_content):
            return True
    
    return False


def update_metadata(master: str) -> str:
    """
    更新 MASTER.md 的元数据
    
    Args:
        master: MASTER.md 内容
    
    Returns:
        更新后的内容
    """
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 更新 updated 字段
    master = re.sub(
        r"updated: \d{4}-\d{2}-\d{2}",
        f"updated: {today}",
        master
    )
    
    # 更新 total_materials 字段
    current_total = int(re.search(r"total_materials: (\d+)", master).group(1))
    master = re.sub(
        r"total_materials: \d+",
        f"total_materials: {current_total + 1}",
        master
    )
    
    return master


def update_index(master: str, material_path: str, section: str) -> str:
    """
    更新素材索引表
    
    Args:
        master: MASTER.md 内容
        material_path: 素材文件路径
        section: 分类编号
    
    Returns:
        更新后的内容
    """
    today = datetime.now().strftime("%Y-%m-%d")
    keyword = Path(material_path).stem.split('-', 3)[-1]
    
    # 找到索引表
    index_pattern = r"(## 📑 素材索引\n\n\| 日期 \| 关键词 \| 分类 \| 文件 \|\n\|------|--------|------|------|\n)"
    match = re.search(index_pattern, master)
    
    if not match:
        print("⚠️ 警告：未找到索引表")
        return master
    
    insert_pos = match.end()
    
    # 生成新行
    new_row = f"| {today} | {keyword} | {section} | [链接]({material_path}) |\n"
    
    # 插入新行
    master = master[:insert_pos] + new_row + master[insert_pos:]
    
    return master
