#!/usr/bin/env python3
"""
brain_query.py — Brain 标准化查询程序

用法:
  python3 brain_query.py "汤安"           # 查询实体
  python3 brain_query.py --all            # 全量索引
  python3 brain_query.py --index          # 只读 index.md
  python3 brain_query.py --concepts       # 只看 concepts/
  python3 brain_query.py --recent 7       # 最近 7 天的更新

原理: 读取实体文件，返回 Compiled Truth + Timeline 摘要
不返回原始材料全文，只返回结构化认知
"""

import argparse
import re
from pathlib import Path
from datetime import datetime, timedelta

BRAIN = Path("/root/.openclaw/brain")
INDEX = BRAIN / "index.md"


def extract_entity_info(filepath: Path) -> dict:
    """提取实体的结构化信息"""
    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return {}

    result = {
        "file": str(filepath.relative_to(BRAIN)),
        "title": filepath.stem,
        "state": "",
        "compiled_truth": "",
        "timeline_count": 0,
        "last_updated": "",
    }

    # State 节
    state_match = re.search(r'## State\s*\n(.*?)(?:\n##|\Z)', content, re.DOTALL)
    if state_match:
        result["state"] = state_match.group(1).strip()[:200]

    # Compiled Truth 节
    ct_match = re.search(
        r'## (?:What They Are Like|Compiled Truth)\s*\n(.*?)(?:\n##|\Z)',
        content, re.DOTALL
    )
    if ct_match:
        result["compiled_truth"] = ct_match.group(1).strip()[:300]

    # Timeline 条目数
    timeline_match = re.search(r'## Timeline\s*\n(.*?)(?:\n---\n|\Z)', content, re.DOTALL)
    if timeline_match:
        dates = re.findall(r'\d{4}-\d{2}-\d{2}', timeline_match.group(1))
        result["timeline_count"] = len(dates)
        result["last_updated"] = max(dates) if dates else ""

    return result


def query_entity(name: str) -> list[dict]:
    """按名称查询实体"""
    files = list(BRAIN.rglob("*.md"))
    name_lower = name.lower()
    results = []
    for f in files:
        if name_lower in f.stem.lower():
            info = extract_entity_info(f)
            if info:
                results.append(info)
    return results


def format_entity(info: dict) -> str:
    """格式化输出单个实体"""
    lines = [
        f"📄 {info['file']}",
    ]
    if info["state"]:
        lines.append(f"   State: {info['state'][:100]}...")
    if info["compiled_truth"]:
        lines.append(f"   CT: {info['compiled_truth'][:150]}...")
    if info["last_updated"]:
        lines.append(f"   更新: {info['last_updated']} | Timeline 条目: {info['timeline_count']}")
    return "\n".join(lines)


def show_all_index():
    """显示全量索引"""
    files = list(BRAIN.rglob("*.md"))
    skip = {"SCHEMA.md", "RESOLVER.md", "log.md", "index.md"}
    entities = [f for f in files if f.name not in skip]

    print(f"\n📚 Brain 全量索引 — 共 {len(entities)} 个实体\n")
    for category in ["people", "companies", "projects", "concepts", "originals", "media"]:
        cat_files = sorted([f for f in entities if f.parent.name == category], key=lambda x: x.stem)
        if cat_files:
            print(f"\n{'='*40}")
            print(f"  [{category.upper()}] ({len(cat_files)} 个)")
            print(f"{'='*40}")
            for f in cat_files:
                info = extract_entity_info(f)
                print(f"  • {f.stem}")
                if info["last_updated"]:
                    print(f"    └─ 最后更新: {info['last_updated']}")
                if info["compiled_truth"]:
                    print(f"    └─ {info['compiled_truth'][:80]}...")
    print()


def show_recent(days: int):
    """显示最近 N 天的更新"""
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    files = list(BRAIN.rglob("*.md"))
    recent = []

    for f in files:
        if f.name in {"SCHEMA.md", "RESOLVER.md", "log.md", "index.md"}:
            continue
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        dates = re.findall(r'\d{4}-\d{2}-\d{2}', content)
        latest = max(dates) if dates else ""
        if latest and latest >= cutoff:
            info = extract_entity_info(f)
            info["latest"] = latest
            recent.append(info)

    recent.sort(key=lambda x: x.get("latest", ""), reverse=True)
    print(f"\n🕐 最近 {days} 天更新:\n")
    for info in recent:
        print(f"  📅 {info.get('latest', '?')}  {info['file']}")
        if info["compiled_truth"]:
            print(f"      {info['compiled_truth'][:100]}...")
    print()


def main():
    parser = argparse.ArgumentParser(description="Brain Query — 标准化查询")
    parser.add_argument("query", nargs="?", help="查询实体名称")
    parser.add_argument("--all", action="store_true", help="显示全量索引")
    parser.add_argument("--index", action="store_true", help="只读 index.md")
    parser.add_argument("--concepts", action="store_true", help="只看 concepts/")
    parser.add_argument("--recent", type=int, metavar="DAYS", help="最近 N 天的更新")
    args = parser.parse_args()

    if args.all:
        show_all_index()
        return

    if args.index:
        if INDEX.exists():
            print(INDEX.read_text(encoding="utf-8"))
        else:
            print("⚠️  index.md 尚不存在")
        return

    if args.recent:
        show_recent(args.recent)
        return

    if args.concepts:
        concepts_dir = BRAIN / "concepts"
        if concepts_dir.exists():
            for f in sorted(concepts_dir.glob("*.md")):
                info = extract_entity_info(f)
                print(f"\n{'='*60}")
                print(f"📄 {f.name}")
                print(f"{'='*60}")
                if info["compiled_truth"]:
                    print(info["compiled_truth"])
                if info["state"]:
                    print(f"\nState: {info['state']}")
        return

    if args.query:
        results = query_entity(args.query)
        if results:
            print(f"\n🔍 找到 {len(results)} 个匹配:\n")
            for info in results:
                print(format_entity(info))
                print()
        else:
            print(f"⚠️  未找到匹配 '{args.query}' 的实体")
            print("   提示: 查看全量索引 → python3 brain_query.py --all")
        return

    # 无参数时显示 usage
    parser.print_help()


if __name__ == "__main__":
    main()
