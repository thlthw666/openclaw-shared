#!/usr/bin/env python3
"""
Dinox LLM Wiki - CLI 入口模块

提供统一的 CLI 入口，调用 ingest/query/lint/maintain 等模块。

用法:
    python3 cli.py ingest <url_or_path>
    python3 cli.py query "<question>"
    python3 cli.py lint
    python3 cli.py status
    python3 cli.py stats
"""

import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ingest import ingest
from query import query
from lint import lint
import argparse


def cmd_ingest(args):
    """摄入素材"""
    result = ingest(args.url, raw_type=args.type, dry_run=args.dry_run)
    
    if result.get("success"):
        print(f"\n✅ 摄入成功!")
        print(f"   素材: {result.get('title', 'unknown')}")
        print(f"   创建页面: {len(result.get('pages_created', []))}")
        print(f"   更新页面: {len(result.get('pages_updated', []))}")
        
        if result.get('log_entry'):
            print(f"\n📝 日志: {result['log_entry']}")
    else:
        print(f"\n❌ 摄入失败: {result.get('error')}")
        return 1
    
    return 0


def cmd_query(args):
    """查询"""
    result = query(args.question, max_results=args.max_results, archive=args.archive)
    
    print(f"\n问题: {result['question']}")
    print(f"方向: {', '.join(result['directions'])}")
    print(f"\n答案:\n{result['answer']['text']}")
    print(f"\n置信度: {result['answer']['confidence']}")
    print(f"检索结果: {len(result['results'])} 条")
    
    if result['answer']['should_archive']:
        print("\n📌 已自动归档此查询")
    
    return 0


def cmd_lint(args):
    """体检"""
    result = lint(auto_fix=args.auto_fix, check_type=args.check_type)
    
    print("\n📊 Lint 体检报告")
    print("=" * 50)
    
    print(f"\n🔍 矛盾检测: {len(result['contradictions'])} 个")
    for item in result['contradictions'][:3]:
        print(f"  - {item['concept']}: {len(item['pages'])} 个页面")
    
    print(f"\n🔗 孤立页面: {len(result['orphaned_pages'])} 个")
    for page in result['orphaned_pages'][:5]:
        print(f"  - {page}")
    
    print(f"\n❌ 孤儿链接: {len(result['broken_links'])} 个")
    for item in result['broken_links'][:5]:
        print(f"  - {item['source_page']} → {item['broken_link']}")
    
    print(f"\n📝 缺失实体: {len(result['missing_entities'])} 个")
    for item in result['missing_entities'][:5]:
        print(f"  - {item['concept']} (出现 {item['mentioned_count']} 次)")
    
    print(f"\n⚠️ 过时决策: {len(result['outdated_decisions'])} 个")
    
    if result['human_review']:
        print(f"\n👤 需要人工判断: {len(result['human_review'])} 项")
    
    if result['auto_fixed'] > 0:
        print(f"\n✅ 自动修复: {result['auto_fixed']} 项")
    
    return 0


def cmd_status(args):
    """状态"""
    wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
    
    print("\n📊 Dinox LLM Wiki 状态")
    print("=" * 50)
    
    if not os.path.exists(wiki_dir):
        print("Wiki 目录不存在")
        return 0
    
    # 统计各类型页面
    stats = {"entities": 0, "decisions": 0, "queries": 0, "summaries": 0}
    
    for root, dirs, files in os.walk(wiki_dir):
        for f in files:
            if f.endswith("_schema.md") or f.startswith("_"):
                continue
            
            if "entities" in root:
                stats["entities"] += 1
            elif "decisions" in root:
                stats["decisions"] += 1
            elif "queries" in root:
                stats["queries"] += 1
            elif "summaries" in root:
                stats["summaries"] += 1
    
    print(f"\n📁 实体: {stats['entities']} 个")
    print(f"⚖️ 决策: {stats['decisions']} 个")
    print(f"❓ 查询: {stats['queries']} 个")
    print(f"📄 摘要: {stats['summaries']} 个")
    
    return 0


def cmd_stats(args):
    """统计"""
    from collections import Counter
    
    wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
    
    print("\n📈 Dinox LLM Wiki 统计")
    print("=" * 50)
    
    if not os.path.exists(wiki_dir):
        print("Wiki 目录不存在")
        return 0
    
    # 统计链接
    all_links = Counter()
    total_links = 0
    
    for root, dirs, files in os.walk(wiki_dir):
        for f in files:
            if not f.endswith(".md") or f.startswith("_"):
                continue
            
            filepath = os.path.join(root, f)
            
            try:
                with open(filepath, "r", encoding="utf-8") as fp:
                    content = fp.read()
                
                import re
                links = re.findall(r'\[\[([^\]]+)\]\]', content)
                
                for link in links:
                    all_links[link] += 1
                    total_links += 1
            except Exception:
                continue
    
    print(f"\n🔗 总链接数: {total_links}")
    print(f"📊 独立页面引用: {len(all_links)} 个")
    
    if all_links:
        print("\n📌 Top 10 链接:")
        for link, count in all_links.most_common(10):
            print(f"  - {link}: {count} 次")
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Dinox LLM Wiki CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # ingest
    ingest_parser = subparsers.add_parser("ingest", help="摄入素材")
    ingest_parser.add_argument("url", help="URL 或本地文件路径")
    ingest_parser.add_argument("--type", "-t", default="article", 
                             choices=["article", "tweet", "doc", "meeting"],
                             help="素材类型")
    ingest_parser.add_argument("--dry-run", action="store_true", help="只预览不执行")
    
    # query
    query_parser = subparsers.add_parser("query", help="查询")
    query_parser.add_argument("question", help="查询问题")
    query_parser.add_argument("--max-results", "-n", type=int, default=10, help="最大结果数")
    query_parser.add_argument("--archive", "-a", action="store_true", help="强制归档")
    
    # lint
    lint_parser = subparsers.add_parser("lint", help="体检")
    lint_parser.add_argument("--auto-fix", action="store_true", help="自动修复")
    lint_parser.add_argument("--check-type", 
                           choices=["contradiction", "orphan", "broken", "missing", "outdated"],
                           help="指定检查类型")
    
    # status
    subparsers.add_parser("status", help="状态")
    
    # stats
    subparsers.add_parser("stats", help="统计")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == "ingest":
        return cmd_ingest(args)
    elif args.command == "query":
        return cmd_query(args)
    elif args.command == "lint":
        return cmd_lint(args)
    elif args.command == "status":
        return cmd_status(args)
    elif args.command == "stats":
        return cmd_stats(args)
    else:
        print(f"未知命令: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
