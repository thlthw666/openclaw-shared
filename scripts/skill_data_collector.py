#!/usr/bin/env python3
"""
Skill Data Collector - 技能数据收集器

为技能添加四信号所需的数据：
1. source_articles: 知识来源（文章 URL、项目、案例）
2. category: 技能类型（browser-automation、data-analysis 等）
3. co_usage: 共同使用频率（与其他技能一起被调用的次数）
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List

# 技能类型映射（基于技能名称推断）
CATEGORY_KEYWORDS = {
    "browser-automation": ["browser", "selenium", "playwright", "puppeteer", "web", "chrome"],
    "data-analysis": ["analysis", "data", "stats", "chart", "graph", "visualization"],
    "document-generation": ["doc", "pdf", "markdown", "report", "template", "export"],
    "api-integration": ["api", "rest", "graphql", "webhook", "http", "request"],
    "workflow-automation": ["workflow", "automation", "task", "cron", "schedule", "pipeline"],
    "knowledge-management": ["wiki", "knowledge", "memory", "brain", "index", "search"],
    "messaging": ["message", "chat", "feishu", "slack", "telegram", "notification"],
    "file-management": ["file", "folder", "drive", "storage", "upload", "download"],
}

def infer_category(skill_name: str, skill_description: str = "") -> str:
    """推断技能类型"""
    text = (skill_name + " " + skill_description).lower()
    
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category
    
    return "other"

def init_skill_data(skill_dir: Path, force: bool = False):
    """初始化技能数据"""
    evolution_file = skill_dir / "evolution.json"
    
    # 读取现有数据
    if evolution_file.exists():
        with open(evolution_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = {}
    
    # 检查是否已有数据
    has_source_articles = "source_articles" in data
    has_category = "category" in data
    has_co_usage = "co_usage" in data
    
    if has_source_articles and has_category and has_co_usage and not force:
        return False  # 已初始化，跳过
    
    # 读取 SKILL.md 获取描述
    skill_md = skill_dir / "SKILL.md"
    description = ""
    if skill_md.exists():
        with open(skill_md, 'r', encoding='utf-8') as f:
            content = f.read()
            # 提取 description 字段
            import re
            match = re.search(r'description:\s*(.+)', content)
            if match:
                description = match.group(1).strip()
    
    # 初始化字段
    if not has_source_articles or force:
        data["source_articles"] = []
    
    if not has_category or force:
        data["category"] = infer_category(skill_dir.name, description)
    
    if not has_co_usage or force:
        data["co_usage"] = {}
    
    # 保存
    with open(evolution_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return True

def collect_source_articles_from_wiki(skill_dir: Path) -> List[str]:
    """从 wiki/raw/ 中收集来源文章"""
    wiki_raw = skill_dir / "wiki" / "raw"
    if not wiki_raw.exists():
        return []
    
    sources = []
    for file in wiki_raw.glob("*.md"):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
                # 提取 frontmatter 中的 source
                import re
                match = re.search(r'^---\n.*?source:\s*(.+?)\n', content, re.MULTILINE | re.DOTALL)
                if match:
                    source = match.group(1).strip()
                    if source and source != "manual":
                        sources.append(source)
        except Exception:
            continue
    
    return sources

def update_source_articles(skill_dir: Path):
    """更新来源文章"""
    evolution_file = skill_dir / "evolution.json"
    if not evolution_file.exists():
        return
    
    with open(evolution_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 从 wiki/raw/ 收集来源
    wiki_sources = collect_source_articles_from_wiki(skill_dir)
    
    # 合并到现有来源
    existing_sources = set(data.get("source_articles", []))
    existing_sources.update(wiki_sources)
    
    data["source_articles"] = list(existing_sources)
    
    # 保存
    with open(evolution_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def init_all_skills(force: bool = False):
    """初始化所有技能"""
    skills_dir = Path.home() / ".openclaw" / "skills"
    
    print("🔄 初始化技能数据...")
    
    initialized = 0
    skipped = 0
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        
        if init_skill_data(skill_dir, force):
            print(f"  ✅ {skill_dir.name}")
            initialized += 1
        else:
            skipped += 1
    
    print(f"\n📊 统计:")
    print(f"  初始化: {initialized} 个")
    print(f"  跳过: {skipped} 个")

def update_all_source_articles():
    """更新所有技能的来源文章"""
    skills_dir = Path.home() / ".openclaw" / "skills"
    
    print("🔄 更新来源文章...")
    
    updated = 0
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        
        evolution_file = skill_dir / "evolution.json"
        if not evolution_file.exists():
            continue
        
        update_source_articles(skill_dir)
        print(f"  ✅ {skill_dir.name}")
        updated += 1
    
    print(f"\n📊 更新了 {updated} 个技能")

def show_statistics():
    """显示统计信息"""
    skills_dir = Path.home() / ".openclaw" / "skills"
    
    print("📊 技能数据统计\n")
    
    category_counts = {}
    total_sources = 0
    skills_with_sources = 0
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        
        evolution_file = skill_dir / "evolution.json"
        if not evolution_file.exists():
            continue
        
        with open(evolution_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 统计类型
        category = data.get("category", "other")
        category_counts[category] = category_counts.get(category, 0) + 1
        
        # 统计来源
        sources = data.get("source_articles", [])
        if sources:
            skills_with_sources += 1
            total_sources += len(sources)
    
    print("**按类型分布**:")
    for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {category}: {count} 个")
    
    print(f"\n**来源文章**:")
    print(f"  有来源的技能: {skills_with_sources} 个")
    print(f"  总来源数: {total_sources} 个")
    print(f"  平均每个技能: {total_sources / max(skills_with_sources, 1):.1f} 个")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Skill Data Collector - 技能数据收集器")
    parser.add_argument("--init", action="store_true", help="初始化所有技能数据")
    parser.add_argument("--force", action="store_true", help="强制重新初始化")
    parser.add_argument("--update-sources", action="store_true", help="更新来源文章")
    parser.add_argument("--stats", action="store_true", help="显示统计信息")
    
    args = parser.parse_args()
    
    if args.init:
        init_all_skills(force=args.force)
    elif args.update_sources:
        update_all_source_articles()
    elif args.stats:
        show_statistics()
    else:
        parser.print_help()
