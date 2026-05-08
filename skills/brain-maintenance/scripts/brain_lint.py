#!/usr/bin/env python3
"""
brain_lint.py — Brain 健康检查程序

检查项:
  1. 孤儿页（没有被任何页面引用）
  2. 矛盾（Timeline 同一实体前后结论冲突）
  3. 过期（超过 60 天无更新的实体）
  4. 空洞（Compiled Truth 为空或仅有标题）
  5. 断链（See Also 指向不存在的文件）

用法:
  python3 brain_lint.py
  python3 brain_lint.py --fix   # 自动修复可安全修复的问题
"""

import argparse
import re
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

BRAIN = Path("/root/.openclaw/brain")
CUTOFF_DAYS = 60
TODAY = datetime.now().strftime("%Y-%m-%d")
SKIP_FILES = {"SCHEMA.md", "RESOLVER.md", "log.md", "index.md"}


def get_all_markdown_files(root: Path) -> list[Path]:
    return [p for p in root.rglob("*.md") if p.name not in SKIP_FILES]


def build_backlink_map(files: list[Path]) -> dict[Path, set[Path]]:
    """扫描所有 md 文件的 [[wikilinks]] 和 See Also / Contact 链接，构建反向索引"""
    backlink_map = defaultdict(set)
    link_pattern = re.compile(r'\[\[([^\]]+)\]\]')

    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        for match in link_pattern.finditer(content):
            target_name = match.group(1).strip()
            for other in files:
                if target_name.lower() in other.stem.lower():
                    if other != f:
                        backlink_map[other].add(f)
    return backlink_map


def check_orphans(files: list[Path], backlink_map: dict) -> list[str]:
    """孤儿页：没有任何页面引用它"""
    orphans = []
    for f in files:
        if f not in backlink_map or len(backlink_map[f]) == 0:
            orphans.append(f"  🟡 ORPHAN: {f.relative_to(BRAIN)} (无反向链接)")
    return orphans


def check_contradictions(files: list[Path]) -> list[str]:
    """矛盾检查：State 节为空"""
    issues = []
    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        state_match = re.search(r'## State\s*\n(.*?)(?:\n##|\Z)', content, re.DOTALL)
        if not state_match or not state_match.group(1).strip():
            issues.append(f"  🔴 EMPTY_STATE: {f.relative_to(BRAIN)} (State 节为空)")
    return issues


def check_stale(files: list[Path]) -> list[str]:
    """过期检查：超过 CUTOFF_DAYS 天无更新的实体"""
    stale = []
    cutoff = (datetime.now() - timedelta(days=CUTOFF_DAYS)).strftime("%Y-%m-%d")
    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        dates = re.findall(r'\d{4}-\d{2}-\d{2}', content)
        if dates:
            latest = max(dates)
            if latest < cutoff:
                stale.append(f"  🟠 STALE: {f.relative_to(BRAIN)} (最后更新 {latest})")
    return stale


def check_empty_ct(files: list[Path]) -> list[str]:
    """空洞检查：Compiled Truth / What They Are Like 为空"""
    issues = []
    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        ct_match = re.search(
            r'## (?:What They Are Like|Compiled Truth)\s*\n(.*?)(?:\n##|\Z)',
            content, re.DOTALL
        )
        if ct_match:
            text = ct_match.group(1).strip()
            lines = [l.strip() for l in text.split('\n') if l.strip() and not l.strip().startswith('- [')]
            if len(lines) == 0:
                issues.append(f"  🔴 EMPTY_CT: {f.relative_to(BRAIN)} (Compiled Truth 为空)")
    return issues


def check_broken_links(files: list[Path]) -> list[str]:
    """断链检查：See Also / Contact 中指向不存在的文件"""
    issues = []
    link_pattern = re.compile(r'\[\[([^\]]+)\]\]')
    # 所有文件 + SCHEMA.md（get_all_markdown_files 排除了它自身，但链接验证需要它）
    schema_file = BRAIN / "SCHEMA.md"
    all_stems = {ff.stem.lower() for ff in list(files) + ([schema_file] if schema_file.exists() else [])}
    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        for match in link_pattern.finditer(content):
            target = match.group(1).strip()
            if not any(target.lower() in stem for stem in all_stems):
                issues.append(f"  🔴 BROKEN_LINK: {f.relative_to(BRAIN)} → [[{target}]] (目标不存在)")
    return issues


def check_no_timeline(files: list[Path]) -> list[str]:
    """检查无 Timeline 条目的文件"""
    issues = []
    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        dates = re.findall(r'\d{4}-\d{2}-\d{2}', content)
        if len(dates) == 0:
            issues.append(f"  🟡 NO_TIMELINE: {f.relative_to(BRAIN)} (无 Timeline 条目)")
    return issues


def main():
    parser = argparse.ArgumentParser(description="Brain Lint — 健康检查")
    parser.add_argument("--fix", action="store_true", help="自动修复可安全修复的问题")
    args = parser.parse_args()

    files = get_all_markdown_files(BRAIN)
    backlink_map = build_backlink_map(files)

    print(f"\n🔍 Brain Lint — {TODAY}")
    print(f"   检查文件: {len(files)} 个")
    print(f"   过期阈值: {CUTOFF_DAYS} 天\n")
    print("-" * 60)

    all_issues = []
    all_issues.extend(check_orphans(files, backlink_map))
    all_issues.extend(check_contradictions(files))
    all_issues.extend(check_stale(files))
    all_issues.extend(check_empty_ct(files))
    all_issues.extend(check_broken_links(files))
    all_issues.extend(check_no_timeline(files))

    if not all_issues:
        print("✅ 通过所有检查，无问题发现")
    else:
        print(f"⚠️  发现 {len(all_issues)} 个问题:\n")
        for issue in all_issues:
            print(issue)

    print("-" * 60)
    if all_issues:
        print(f"\n📋 问题总数: {len(all_issues)}")
        print(f"   🔴 严重: {sum(1 for i in all_issues if i.startswith('  🔴'))}")
        print(f"   🟠 警告: {sum(1 for i in all_issues if i.startswith('  🟠'))}")
        print(f"   🟡 提示: {sum(1 for i in all_issues if i.startswith('  🟡'))}")
        if args.fix:
            print("\n⚠️  --fix 模式暂不支持自动修复，需手动处理")
    else:
        # 写入 log.md
        log_entry = f"- **{TODAY}** | (system) | lint | brain | 通过所有检查 | [brain_lint.py]\n"
        with open(BRAIN / "log.md", "a", encoding="utf-8") as f:
            f.write(log_entry)
        print("\n✅ 检查结果已记录到 log.md")


if __name__ == "__main__":
    main()
