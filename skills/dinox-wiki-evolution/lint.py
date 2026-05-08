#!/usr/bin/env python3
"""
Dinox LLM Wiki - Lint 体检模块

功能:
- 矛盾检测：同一概念在不同页面的说法是否一致
- 孤立页面检测：没有任何链接指向的页面
- 孤儿链接检测：指向不存在的页面的链接
- 缺失实体检测：被频繁提及但没有独立页的概念
- 过时决策检测：决策页是否被新信息推翻

参考: nashsu/llm_wiki 的 Lint 设计
"""

import json
import re
import os
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

# ============== 配置 ==============
DINO_BOX_ID = os.environ.get("DINO_BOX_ID", "019d3dd9-30ce-76c1-9597-af7ef984be61")
LLM_API_URL = os.environ.get("LLM_API_URL", "http://localhost:11434/api/generate")
LLM_MODEL = os.environ.get("LLM_MODEL", "qwen2.5:7b")

# ============== 1. 矛盾检测 ==============
def check_contradictions() -> List[Dict[str, Any]]:
    """
    检查同一概念在不同页面的说法是否一致。
    
    Returns:
        矛盾列表
    """
    contradictions = []
    
    # 加载所有 wiki 页面
    pages = load_all_pages()
    
    # 按概念分组
    concept_pages = defaultdict(list)
    
    for page in pages:
        page_id = page["page_id"]
        content = page["content"]
        title = page.get("title", page_id)
        
        # 提取 frontmatter 中的 type
        frontmatter = parse_frontmatter(content)
        
        if frontmatter.get("type") == "entity":
            entity_type = frontmatter.get("entity_type", "concept")
            
            # 按实体类型分组
            key = f"{entity_type}:{title}"
            concept_pages[key].append(page)
    
    # 检查同一概念是否有矛盾
    for concept, pages in concept_pages.items():
        if len(pages) < 2:
            continue
        
        # 提取定义
        definitions = []
        for page in pages:
            content = page["content"]
            
            # 查找定义段落
            def_match = re.search(r'##\s*定义\s*\n+(.+?)(?=\n##|\Z)', content, re.DOTALL)
            if def_match:
                definitions.append(def_match.group(1).strip())
        
        # 如果定义不一致，标记为矛盾
        if len(set(definitions)) > 1:
            contradictions.append({
                "concept": concept,
                "pages": [p["page_id"] for p in pages],
                "conflicts": definitions
            })
    
    return contradictions


# ============== 2. 孤立页面检测 ==============
def find_orphaned_pages() -> List[str]:
    """
    找出没有任何链接指向的页面。
    
    Returns:
        孤立页面列表
    """
    orphaned = []
    
    # 加载所有 wiki 页面
    pages = load_all_pages()
    
    # 构建链接图
    all_links = set()
    linked_pages = set()
    
    for page in pages:
        page_id = page["page_id"]
        content = page["content"]
        
        # 提取 wikilinks [[link]]
        links = re.findall(r'\[\[([^\]]+)\]\]', content)
        
        for link in links:
            all_links.add(link)
            linked_pages.add(link)
    
    # 找出没有被链接的页面
    page_ids = {p["page_id"].replace(".md", "") for p in pages}
    
    for page in pages:
        page_id = page["page_id"].replace(".md", "")
        
        # 排除系统页面
        if page_id.startswith("_") or page_id.startswith("."):
            continue
        
        if page_id not in linked_pages and page_id in page_ids:
            orphaned.append(page["page_id"])
    
    return orphaned


# ============== 3. 孤儿链接检测 ==============
def find_broken_links() -> List[Dict[str, Any]]:
    """
    找出指向不存在页面的链接。
    
    Returns:
        孤儿链接列表
    """
    broken_links = []
    
    # 加载所有 wiki 页面
    pages = load_all_pages()
    
    # 构建已知页面集合
    known_pages = set()
    for page in pages:
        page_id = page["page_id"].replace(".md", "")
        known_pages.add(page_id)
        
        # 也添加带下划线的版本
        if page_id.startswith("_"):
            known_pages.add(page_id[1:])
    
    # 检查每个页面的链接
    for page in pages:
        page_id = page["page_id"]
        content = page["content"]
        
        # 提取 wikilinks
        links = re.findall(r'\[\[([^\]]+)\]\]', content)
        
        for link in links:
            link_id = link.replace(".md", "")
            
            # 排除外部链接
            if link.startswith("http") or link.startswith("mailto"):
                continue
            
            # 检查链接是否存在
            if link_id not in known_pages and link_id not in known_pages:
                broken_links.append({
                    "source_page": page_id,
                    "broken_link": link
                })
    
    return broken_links


# ============== 4. 缺失实体检测 ==============
def find_missing_entities() -> List[Dict[str, Any]]:
    """
    找出被频繁提及但没有独立页的概念。
    
    Returns:
        缺失实体列表
    """
    missing = []
    
    # 加载所有 wiki 页面
    pages = load_all_pages()
    
    # 统计每个词出现的次数
    word_counts = defaultdict(int)
    page_titles = set()
    
    for page in pages:
        title = page.get("title", page["page_id"].replace(".md", ""))
        page_titles.add(title.lower())
        
        content = page["content"]
        
        # 提取所有中文词（简单分词）
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', content)
        
        for word in words:
            if len(word) >= 3:  # 至少3个字符
                word_counts[word] += 1
    
    # 找出高频但没有独立页的概念
    # 过滤掉常见词
    common_words = {"这个", "那个", "什么", "怎么", "如何", "为什么", "因为", "所以", "但是", "如果", "那么"}
    
    for word, count in sorted(word_counts.items(), key=lambda x: x[1], reverse=True):
        if word in common_words:
            continue
        
        # 出现5次以上但没有对应页面
        if count >= 5 and word.lower() not in page_titles:
            missing.append({
                "concept": word,
                "mentioned_count": count,
                "suggestion": f"建议创建独立页面: [[entity:{word}]]"
            })
    
    return missing[:10]  # 最多返回10个


# ============== 5. 过时决策检测 ==============
def find_outdated_decisions() -> List[Dict[str, Any]]:
    """
    检查决策是否被新信息推翻。
    
    Returns:
        过时决策列表
    """
    outdated = []
    
    # 加载所有 wiki 页面
    pages = load_all_pages()
    
    for page in pages:
        page_id = page["page_id"]
        content = page["content"]
        
        # 只检查 decision 类型的页面
        frontmatter = parse_frontmatter(content)
        
        if frontmatter.get("type") != "decision":
            continue
        
        # 检查状态
        status = frontmatter.get("status", "active")
        
        if status == "active":
            # 检查是否有 "revoked" 或 "superseded" 标记
            if "已撤销" in content or "已推翻" in content or "已过时" in content:
                outdated.append({
                    "decision_id": page_id,
                    "reason": "页面内容显示已过时，但 status 未更新",
                    "current_status": status
                })
        
        # 检查撤销条件是否满足
        revoked_if = frontmatter.get("revoked_if", "")
        if revoked_if and "TODO" not in revoked_if:
            # 这里需要 LLM 判断是否满足撤销条件
            # 简化版：只检查是否包含"已验证"等关键词
            if "已验证" in content or "已确认" in content:
                # 需要进一步判断
                pass
    
    return outdated


# ============== 主入口 ==============
def lint(auto_fix: bool = False, check_type: Optional[str] = None) -> Dict[str, Any]:
    """
    主入口：Wiki 体检。
    
    Args:
        auto_fix: 是否自动修复
        check_type: 检查类型（contradiction|orphan|broken|missing|outdated）
        
    Returns:
        体检报告
    """
    report = {
        "contradictions": [],
        "orphaned_pages": [],
        "broken_links": [],
        "missing_entities": [],
        "outdated_decisions": [],
        "auto_fixed": 0,
        "human_review": []
    }
    
    # 执行各项检查
    if check_type is None or check_type == "contradiction":
        report["contradictions"] = check_contradictions()
    
    if check_type is None or check_type == "orphan":
        report["orphaned_pages"] = find_orphaned_pages()
    
    if check_type is None or check_type == "broken":
        report["broken_links"] = find_broken_links()
    
    if check_type is None or check_type == "missing":
        report["missing_entities"] = find_missing_entities()
    
    if check_type is None or check_type == "outdated":
        report["outdated_decisions"] = find_outdated_decisions()
    
    # 自动修复
    if auto_fix:
        fixed = auto_fix_issues(report)
        report["auto_fixed"] = fixed
    
    # 标记需要人工判断的问题
    report["human_review"] = categorize_human_review(report)
    
    return report


def auto_fix_issues(report: Dict) -> int:
    """自动修复能修复的问题"""
    fixed_count = 0
    
    # 修复孤儿链接
    for item in report.get("broken_links", []):
        source_page = item["source_page"]
        broken_link = item["broken_link"]
        
        try:
            # 读取页面
            wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
            filepath = os.path.join(wiki_dir, source_page)
            
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            # 移除损坏的链接（替换为空或注释）
            # 这里简化处理，实际可以更智能
            new_content = content.replace(f"[[{broken_link}]]", f"[[{broken_link}]] (待确认)")
            
            # 写回
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            
            fixed_count += 1
            
        except Exception as e:
            print(f"自动修复失败: {e}")
    
    return fixed_count


def categorize_human_review(report: Dict) -> List[Dict[str, Any]]:
    """将问题分类为需要人工判断的"""
    human_review = []
    
    # 矛盾需要人工判断
    for item in report.get("contradictions", []):
        human_review.append({
            "type": "contradiction",
            "severity": "high",
            "item": item,
            "action": "请人工判断哪个版本是正确的"
        })
    
    # 缺失实体需要人工判断
    for item in report.get("missing_entities", []):
        human_review.append({
            "type": "missing_entity",
            "severity": "medium",
            "item": item,
            "action": "请判断是否需要创建独立页面"
        })
    
    # 过时决策需要人工判断
    for item in report.get("outdated_decisions", []):
        human_review.append({
            "type": "outdated_decision",
            "severity": "high",
            "item": item,
            "action": "请判断是否需要更新决策状态"
        })
    
    return human_review


# ============== 辅助函数 ==============
def load_all_pages() -> List[Dict[str, Any]]:
    """加载所有 wiki 页面"""
    pages = []
    wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
    
    if not os.path.exists(wiki_dir):
        return pages
    
    for root, dirs, files in os.walk(wiki_dir):
        for filename in files:
            if not filename.endswith(".md"):
                continue
            
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, wiki_dir)
            
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                pages.append({
                    "page_id": rel_path,
                    "title": filename.replace("_schema.md", "").replace(".md", ""),
                    "content": content
                })
            except Exception:
                continue
    
    return pages


def parse_frontmatter(content: str) -> Dict[str, Any]:
    """解析 frontmatter"""
    frontmatter = {}
    
    match = re.match(r'^---\n(.+?)\n---', content, re.DOTALL)
    if match:
        fm_text = match.group(1)
        
        for line in fm_text.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()
    
    return frontmatter


# ============== CLI 入口 ==============
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Dinox LLM Wiki Lint")
    parser.add_argument("--auto-fix", action="store_true", help="自动修复问题")
    parser.add_argument("--check-type", choices=["contradiction", "orphan", "broken", "missing", "outdated"], 
                      help="指定检查类型")
    
    args = parser.parse_args()
    
    report = lint(args.auto_fix, args.check_type)
    
    print("\n📊 Lint 体检报告")
    print("=" * 50)
    
    print(f"\n🔍 矛盾检测: {len(report['contradictions'])} 个")
    for item in report['contradictions'][:3]:
        print(f"  - {item['concept']}: {len(item['pages'])} 个页面")
    
    print(f"\n🔗 孤立页面: {len(report['orphaned_pages'])} 个")
    for page in report['orphaned_pages'][:5]:
        print(f"  - {page}")
    
    print(f"\n❌ 孤儿链接: {len(report['broken_links'])} 个")
    for item in report['broken_links'][:5]:
        print(f"  - {item['source_page']} → {item['broken_link']}")
    
    print(f"\n📝 缺失实体: {len(report['missing_entities'])} 个")
    for item in report['missing_entities'][:5]:
        print(f"  - {item['concept']} (出现 {item['mentioned_count']} 次)")
    
    print(f"\n⚠️ 过时决策: {len(report['outdated_decisions'])} 个")
    for item in report['outdated_decisions'][:3]:
        print(f"  - {item['decision_id']}: {item['reason']}")
    
    if report['human_review']:
        print(f"\n👤 需要人工判断: {len(report['human_review'])} 项")
        for item in report['human_review'][:3]:
            print(f"  - [{item['severity']}] {item['type']}: {item['action']}")
    
    if report['auto_fixed'] > 0:
        print(f"\n✅ 自动修复: {report['auto_fixed']} 项")
