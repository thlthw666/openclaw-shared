#!/usr/bin/env python3
"""
sync_descriptions.py - 从 SKILL.md 索引表同步 description 到碎片文件
正确处理 UTF-8 编码，避免 sed 破坏中文字符

用法: python3 sync_descriptions.py <skill_name> [skills_dir]
"""

import sys
import os
import re

def parse_index_table(skill_file):
    """从 SKILL.md 索引表提取 filename → (description, when_to_read) 映射"""
    mapping = {}
    with open(skill_file, 'r', encoding='utf-8') as f:
        for line in f:
            # 匹配: | [标题](references/文件名.md) | 描述 | 何时读取 |
            m = re.match(r'\|\s*\[([^\]]+)\]\(references/([^)]+)\)\s*\|\s*([^|]+)\|\s*([^|]*)\|', line)
            if m:
                title = m.group(1).strip()
                filename = m.group(2).strip()
                desc = m.group(3).strip()
                when = m.group(4).strip() if m.group(4) else ''
                mapping[filename] = {'title': title, 'description': desc, 'when': when}
    return mapping

def update_fragment(filepath, title, description):
    """更新碎片文件的 YAML frontmatter"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否有 YAML frontmatter
    if content.startswith('---\n'):
        # 找到第二个 ---
        second_dash = content.index('---', 4)
        yaml_section = content[4:second_dash]
        body = content[second_dash+4:]  # skip "---\n"
        
        # 重写 YAML
        new_yaml = f'---\ntitle: "{title}"\ndescription: "{description}"\n---\n'
        new_content = new_yaml + body
    else:
        # 没有 YAML，添加
        new_content = f'---\ntitle: "{title}"\ndescription: "{description}"\n---\n\n{content}'
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

def main():
    skill_name = sys.argv[1] if len(sys.argv) > 1 else None
    skills_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/.openclaw/skills')
    
    if not skill_name:
        print("用法: python3 sync_descriptions.py <skill_name> [skills_dir]")
        sys.exit(1)
    
    skill_dir = os.path.join(skills_dir, skill_name)
    
    # 查找 SKILL.md
    skill_file = os.path.join(skill_dir, 'SKILL.md')
    if not os.path.exists(skill_file):
        # 搜索子目录
        for root, dirs, files in os.walk(skill_dir):
            if 'SKILL.md' in files:
                skill_file = os.path.join(root, 'SKILL.md')
                break
    
    if not os.path.exists(skill_file):
        print(f"❌ 找不到 {skill_name} 的 SKILL.md")
        sys.exit(1)
    
    skill_base = os.path.dirname(skill_file)
    refs_dir = os.path.join(skill_base, 'references')
    
    if not os.path.isdir(refs_dir):
        print(f"❌ {skill_name} 没有 references/ 目录")
        sys.exit(1)
    
    print(f"🔄 同步 description: {skill_name}")
    
    # 解析索引表
    mapping = parse_index_table(skill_file)
    
    if not mapping:
        print("❌ SKILL.md 中没有找到索引表")
        sys.exit(1)
    
    synced = 0
    for filename, info in mapping.items():
        filepath = os.path.join(refs_dir, filename)
        if not os.path.exists(filepath):
            print(f"  ⚠️ {filename} 不存在，跳过")
            continue
        
        update_fragment(filepath, info['title'], info['description'])
        synced += 1
        print(f"  ✅ {filename}")
    
    print(f"\n✅ 同步完成: {synced} 个碎片")

if __name__ == '__main__':
    main()
