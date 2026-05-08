#!/usr/bin/env python3
"""
LLM Wiki Lint — 结构体检和语义体检
用法：
  python3 lint.py --project /path/to/llm-wiki --mode structural
  python3 lint.py --project /path/to/llm-wiki --mode semantic
  python3 lint.py --project /path/to/llm-wiki --mode all
"""

import argparse
import os
import re
import sys
from pathlib import Path


def extract_wikilinks(content: str) -> list[str]:
    """提取所有 [[wikilink]]"""
    return re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', content)


def build_slug_map(wiki_dir: Path) -> dict[str, Path]:
    """构建 slug -> 文件路径 映射"""
    slug_map = {}
    for f in wiki_dir.rglob('*.md'):
        rel = f.relative_to(wiki_dir)
        slug = str(rel.with_suffix('')).lower()
        slug_map[slug] = f
        # 也按文件名索引
        slug_map[f.stem.lower()] = f
    return slug_map


def run_structural_lint(project_path: Path) -> list[dict]:
    """结构体检：孤儿页面、断链、无出站链接"""
    wiki_dir = project_path / 'wiki'
    if not wiki_dir.exists():
        return []
    
    slug_map = build_slug_map(wiki_dir)
    results = []
    
    # 统计入站链接
    inbound = {slug: 0 for slug in slug_map}
    
    for f in wiki_dir.rglob('*.md'):
        if f.name in ('index.md', 'log.md'):
            continue
        content = f.read_text(encoding='utf-8')
        for link in extract_wikilinks(content):
            lookup = link.lower()
            if lookup in inbound:
                inbound[lookup] += 1
    
    for slug, count in inbound.items():
        if count == 0:
            f = slug_map[slug]
            results.append({
                'type': 'orphan',
                'severity': 'info',
                'page': str(f.relative_to(wiki_dir)),
                'detail': 'No other pages link to this page.'
            })
    
    # 检查断链
    for f in wiki_dir.rglob('*.md'):
        content = f.read_text(encoding='utf-8')
        rel_dir = f.parent.relative_to(wiki_dir)
        for link in extract_wikilinks(content):
            lookup = link.lower()
            if lookup not in slug_map:
                results.append({
                    'type': 'broken-link',
                    'severity': 'warning',
                    'page': str(f.relative_to(wiki_dir)),
                    'detail': f'Broken link: [[{link}]] — target page not found.'
                })
            else:
                # 检查出站链接
                target = slug_map[lookup]
                outlinks = extract_wikilinks(target.read_text(encoding='utf-8'))
                if len(outlinks) == 0 and target.name not in ('index.md', 'log.md'):
                    results.append({
                        'type': 'no-outlinks',
                        'severity': 'info',
                        'page': str(target.relative_to(wiki_dir)),
                        'detail': 'This page has no [[wikilink]] references to other pages.'
                    })
    
    return results


def run_semantic_lint(project_path: Path) -> list[dict]:
    """语义体检：调用 LLM 检查矛盾、过时、缺失"""
    import os
    
    wiki_dir = project_path / 'wiki'
    if not wiki_dir.exists():
        return []
    
    # 收集所有页面的摘要
    summaries = []
    for f in wiki_dir.rglob('*.md'):
        if f.name == 'log.md':
            continue
        content = f.read_text(encoding='utf-8')
        preview = content[:500] + ('...' if len(content) > 500 else '')
        rel = f.relative_to(wiki_dir)
        summaries.append(f"### {rel}\n{preview}\n")
    
    if not summaries:
        return []
    
    prompt = """你是一个 wiki 质量分析师。审查以下 wiki 页面摘要，识别问题。

对于每个问题，使用以下格式输出：
---LINT: type | severity | Short title---
问题描述
PAGES: page1.md, page2.md
---END LINT---

类型：
- contradiction: 两页面说法冲突
- stale: 信息过时
- missing-page: 被引用但无专页
- suggestion: 建议补充

严重度：warning / info

只报告真实问题，不要虚构。

""" + "\n\n".join(summaries)
    
    api_key = os.environ.get('LLM_API_KEY', os.environ.get('OPENAI_API_KEY', ''))
    if not api_key:
        print("[lint:semantic] 跳过：未设置 LLM_API_KEY")
        return []
    
    try:
        import requests
        resp = requests.post(
            f"{os.environ.get('LLM_API_BASE', 'https://api.openai.com/v1')}/chat/completions",
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': os.environ.get('LLM_MODEL', 'gpt-4o'),
                'messages': [{'role': 'user', 'content': prompt}],
                'temperature': 0.1
            },
            timeout=60
        )
        resp.raise_for_status()
        raw = resp.json()['choices'][0]['message']['content']
    except Exception as e:
        print(f"[lint:semantic] LLM 调用失败: {e}")
        return []
    
    results = []
    pattern = r'---LINT:\s*([^\n|]+?)\s*\|\s*([^\n|]+?)\s*\|\s*([^\n-]+?)\s*---\n([\s\S]*?)---END LINT---'
    for match in re.finditer(pattern, raw):
        raw_type = match.group(1).strip()
        severity = match.group(2).strip()
        title = match.group(3).strip()
        body = match.group(4).strip()
        
        pages_match = re.search(r'PAGES:\s*(.+)$', body)
        pages = pages_match.group(1).split(',') if pages_match else []
        
        results.append({
            'type': 'semantic',
            'severity': severity,
            'page': title,
            'detail': body.replace(f'PAGES: {pages_match.group(1) if pages_match else ""}', '').strip(),
            'affected_pages': [p.strip() for p in pages]
        })
    
    return results


def main():
    parser = argparse.ArgumentParser(description='LLM Wiki Lint')
    parser.add_argument('--project', required=True, help='LLM Wiki 项目目录')
    parser.add_argument('--mode', choices=['structural', 'semantic', 'all'], default='all')
    
    args = parser.parse_args()
    project = Path(args.project)
    
    all_results = []
    
    if args.mode in ('structural', 'all'):
        print("[lint] 运行结构体检...")
        results = run_structural_lint(project)
        all_results.extend(results)
        print(f"[lint] 结构体检: {len(results)} 个问题")
    
    if args.mode in ('semantic', 'all'):
        print("[lint] 运行语义体检...")
        results = run_semantic_lint(project)
        all_results.extend(results)
        print(f"[lint] 语义体检: {len(results)} 个问题")
    
    # 输出
    if all_results:
        print(f"\n{'='*60}")
        print(f"LLM Wiki Lint 报告 — {len(all_results)} 个问题")
        print(f"{'='*60}")
        for r in all_results:
            icon = '🔴' if r['severity'] == 'warning' else '🟡'
            print(f"{icon} [{r['type']}] {r['page']}")
            print(f"   {r['detail'][:80]}")
        print(f"{'='*60}")
    else:
        print("[lint] ✅ 未发现问题")


if __name__ == '__main__':
    main()
