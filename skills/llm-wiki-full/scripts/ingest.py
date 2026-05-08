#!/usr/bin/env python3
"""
LLM Wiki Ingest — 收录原始文档到 raw/ 目录
用法：
  python3 ingest.py --url "https://..." --project /path/to/llm-wiki
  python3 ingest.py --file /path/to/doc.md --project /path/to/llm-wiki
  python3 ingest.py --text "文本内容" --slug "my-note" --project /path/to/llm-wiki
"""

import argparse
import hashlib
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None


def slugify(text: str) -> str:
    """简单 slug 生成"""
    import re
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text[:60].strip('-')


def fetch_url(url: str) -> tuple[str, str]:
    """获取 URL 内容，返回 (title, content)"""
    if requests is None:
        raise RuntimeError("需要安装 requests: pip install requests")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    
    # 简单提取 title
    title_match = resp.text.find('<title')
    if title_match != -1:
        start = resp.text.find('>', title_match) + 1
        end = resp.text.find('</title>', start)
        title = resp.text[start:end].strip()
    else:
        title = slugify(url)
    
    # 简单提取正文（移除 HTML 标签）
    import re
    content = re.sub(r'<script[^>]*>.*?</script>', '', resp.text, flags=re.DOTALL)
    content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL)
    content = re.sub(r'<[^>]+>', ' ', content)
    content = re.sub(r'\s+', ' ', content).strip()
    
    return title, content


def compute_hash(content: str) -> str:
    """SHA256 哈希"""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]


def ingest(args: argparse.Namespace) -> str:
    """主 ingest 逻辑"""
    project = Path(args.project)
    raw_dir = project / 'raw'
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    # 获取内容和标题
    if args.url:
        title, content = fetch_url(args.url)
        slug = slugify(title) if not args.slug else args.slug
    elif args.file:
        with open(args.file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        title = Path(args.file).stem
        slug = args.slug or slugify(title)
    elif args.text:
        content = args.text
        title = args.slug or 'note'
        slug = args.slug or slugify(title[:30])
    else:
        raise ValueError("必须提供 --url 或 --file 或 --text")
    
    # 生成文件名
    date = datetime.now().strftime('%Y-%m-%d')
    filename = f"{date}-{slug}.md"
    filepath = raw_dir / filename
    
    # 检查哈希（增量缓存）
    content_hash = compute_hash(content)
    cache_file = raw_dir / f".{slug}.hash"
    if cache_file.exists() and cache_file.read_text() == content_hash:
        print(f"[ingest] 跳过（内容未变）: {filename}")
        return str(filepath)
    
    # 写入文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"# {title}\n\n")
        f.write(f"> 来源：{args.url or args.file or 'text'}\n")
        f.write(f"> 收录时间：{datetime.now().isoformat()}\n\n")
        f.write(content)
    
    # 保存哈希
    cache_file.write_text(content_hash)
    
    print(f"[ingest] 已收录: {filename}")
    print(f"[ingest] 路径: {filepath}")
    
    # 追加到 log
    log_path = project / 'wiki' / 'log.md'
    if log_path.exists():
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write(f"- **Ingest**: {filename}\n")
    
    return str(filepath)


def main():
    parser = argparse.ArgumentParser(description='LLM Wiki Ingest')
    parser.add_argument('--project', required=True, help='LLM Wiki 项目目录')
    parser.add_argument('--url', help='URL 地址')
    parser.add_argument('--file', help='本地文件路径')
    parser.add_argument('--text', help='直接输入文本')
    parser.add_argument('--slug', help='自定义 slug（用于文件名）')
    
    args = parser.parse_args()
    
    try:
        path = ingest(args)
        print(f"[OK] {path}")
    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
