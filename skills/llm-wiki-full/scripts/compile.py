#!/usr/bin/env python3
"""
LLM Wiki Compile — 两步链式处理
Step 1: LLM 分析 → 输出结构化分析报告
Step 2: 基于分析结果 → 生成 wiki 页面

用法：
  python3 compile.py --project /path/to/llm-wiki
  python3 compile.py --project /path/to/llm-wiki --source "raw/2026-04-29-my-article.md"
  python3 compile.py --project /path/to/llm-wiki --incremental  # 只处理新文档
"""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# 可扩展：支持多 LLM Provider
LLM_API = os.environ.get('LLM_API', '')
LLM_MODEL = os.environ.get('LLM_MODEL', 'gpt-4o')
LLM_API_BASE = os.environ.get('LLM_API_BASE', 'https://api.openai.com/v1')


def call_llm(system: str, user: str, model: str = None) -> str:
    """调用 LLM API"""
    import os
    
    model = model or os.environ.get('LLM_MODEL', 'gpt-4o')
    api_key = os.environ.get('LLM_API_KEY', os.environ.get('OPENAI_API_KEY', ''))
    api_base = os.environ.get('LLM_API_BASE', 'https://api.openai.com/v1')
    
    if not api_key:
        raise RuntimeError("需要设置 LLM_API_KEY 或 OPENAI_API_KEY 环境变量")
    
    try:
        import requests
    except ImportError:
        raise RuntimeError("需要安装 requests: pip install requests")
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': user}
        ],
        'temperature': 0.3
    }
    
    resp = requests.post(
        f"{api_base}/chat/completions",
        headers=headers,
        json=data,
        timeout=120
    )
    resp.raise_for_status()
    return resp.json()['choices'][0]['message']['content']


def compute_hash(content: str) -> str:
    return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]


def step1_analyze(source_path: Path, project_path: Path) -> dict:
    """Step 1: 分析文档"""
    print(f"[compile:step1] 分析: {source_path.name}")
    
    content = source_path.read_text(encoding='utf-8')
    
    # 读取分析 prompt 模板
    prompt_path = project_path.parent / 'skills' / 'llm-wiki-full' / 'references' / 'analyze-prompt.md'
    if prompt_path.exists():
        template = prompt_path.read_text(encoding='utf-8')
    else:
        template = """你是一个专业的知识分析师。分析以下文档，输出结构化的分析报告。
        
源文件：{source_path}
文档内容：
{content}

请分析：
1. 实体（人物/组织/产品/工具）
2. 核心概念
3. 核心观点（3-5个）
4. 重要引用
5. 与已有知识库的关联
6. 矛盾点与存疑
7. 知识缺口"""
    
    user_prompt = template.format(source_path=str(source_path), content=content[:8000])
    system_prompt = "你是一个专业的知识分析师。"
    
    try:
        report = call_llm(system_prompt, user_prompt)
    except Exception as e:
        print(f"[compile:step1:warn] LLM 调用失败，使用规则提取: {e}")
        # 降级：使用规则提取
        report = rule_based_analyze(content, source_path.name)
    
    # 保存分析报告
    analysis_dir = project_path / '.analysis'
    analysis_dir.mkdir(exist_ok=True)
    report_path = analysis_dir / f"{source_path.stem}-analysis.md"
    report_path.write_text(report, encoding='utf-8')
    
    print(f"[compile:step1] 完成: {report_path.name}")
    return {'report': report, 'report_path': str(report_path)}


def rule_based_analyze(content: str, filename: str) -> str:
    """降级方案：规则提取"""
    import re
    
    # 简单提取句子
    sentences = re.split(r'[。！？\n]', content)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10][:20]
    
    report = f"""# 文档分析报告：{filename}

## 1. 实体
（未识别，需要 LLM 分析）

## 2. 概念
（未识别，需要 LLM 分析）

## 3. 核心观点
1. {'。'.join(sentences[:3]) if sentences else '（见原文）'}

## 4. 重要引用
（未提取，需要 LLM 分析）

## 5. 已有知识库关联
（未分析，需要 LLM 分析）

## 6. 矛盾与存疑
（未分析，需要 LLM 分析）

## 7. 知识缺口
（未分析，需要 LLM 分析）
"""
    return report


def step2_generate(source_path: Path, analysis: dict, project_path: Path) -> list:
    """Step 2: 生成 wiki 页面"""
    print(f"[compile:step2] 生成 wiki 页面")
    
    report = analysis['report']
    
    # 读取生成 prompt 模板
    prompt_path = project_path.parent / 'skills' / 'llm-wiki-full' / 'references' / 'generate-prompt.md'
    if prompt_path.exists():
        template = prompt_path.read_text(encoding='utf-8')
    else:
        template = """你是一个知识库生成专家。基于分析报告生成 wiki 页面。

分析报告：
{report}

请为这个项目生成 wiki 页面。使用 ---FILE: path --- content ---END FILE--- 格式输出文件。

必须生成：
1. wiki/sources/{slug}.md（摘要页）
2. wiki/entities/ 相关实体页（如有）
3. wiki/concepts/ 相关概念页（如有）

所有文件必须使用 markdown 格式，包含完整的 frontmatter。"""
    
    slug = source_path.stem
    user_prompt = template.format(
        source_path=str(source_path),
        slug=slug,
        report=report,
        project_path=str(project_path)
    )
    
    schema_path = project_path / 'schema.md'
    purpose_path = project_path / 'purpose.md'
    index_path = project_path / 'wiki' / 'index.md'
    
    context = ""
    if schema_path.exists():
        context += f"\n\n## Schema\n{schema_path.read_text(encoding='utf-8')}"
    if purpose_path.exists():
        context += f"\n\n## Purpose\n{purpose_path.read_text(encoding='utf-8')}"
    if index_path.exists():
        context += f"\n\n## Current Index\n{index_path.read_text(encoding='utf-8')[:2000]}"
    
    system_prompt = f"""你是一个知识库生成专家。基于分析报告，严格按照以下格式生成 wiki 页面：

---FILE: wiki/sources/test.md ---
---
title: 示例
type: source
date: 2026-01-01
---
## 关键洞察
内容
---END FILE---

重要规则：
1. 路径必须以 wiki/ 开头
2. frontmatter 必须包含 title, type, date
3. 所有 wikilink 使用 [[page-name]] 格式
4. 不要生成目录页（index.md）和日志页（log.md）"""

    try:
        raw_output = call_llm(system_prompt, user_prompt + context)
    except Exception as e:
        print(f"[compile:step2:error] LLM 生成失败: {e}")
        return []
    
    # 解析 FILE 块
    wiki_dir = project_path / 'wiki'
    wiki_dir.mkdir(parents=True, exist_ok=True)
    written = []
    
    # 匹配 ---FILE: path --- content ---END FILE--- 格式
    pattern = r'---FILE:\s*([^\n]+?)\s*---\n([\s\S]*?)---END FILE---'
    for match in re.finditer(pattern, raw_output):
        rel_path = match.group(1).strip()
        file_content = match.group(2).strip()
        
        # 安全检查
        if '..' in rel_path or not rel_path.startswith('wiki/'):
            print(f"[compile:step2:warn] 跳过不安全路径: {rel_path}")
            continue
        
        # 写入文件
        out_path = project_path / rel_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 追加到 log.md
        if 'log.md' in rel_path:
            existing = out_path.read_text(encoding='utf-8') if out_path.exists() else ''
            file_content = existing + '\n\n' + file_content
        
        out_path.write_text(file_content, encoding='utf-8')
        written.append(str(out_path))
        print(f"[compile:step2] 写入: {rel_path}")
    
    print(f"[compile:step2] 共写入 {len(written)} 个文件")
    return written


def compile(args: argparse.Namespace):
    project = Path(args.project)
    
    if not project.exists():
        raise FileNotFoundError(f"项目目录不存在: {project}")
    
    raw_dir = project / 'raw'
    if not raw_dir.exists():
        raise FileNotFoundError(f"raw/ 目录不存在: {raw_dir}")
    
    # 确定要编译的源文件
    if args.source:
        sources = [Path(args.source)]
    else:
        sources = list(raw_dir.glob('*.md'))
    
    if not sources:
        print("[compile] 没有找到待编译的文档")
        return
    
    all_written = []
    
    for source in sources:
        if args.incremental:
            # 增量：检查哈希
            content = source.read_text(encoding='utf-8')
            h = compute_hash(content)
            cache = source.parent / f".{source.stem}.compiled"
            if cache.exists() and cache.read_text() == h:
                print(f"[compile] 跳过（已编译）: {source.name}")
                continue
        
        try:
            # Step 1: 分析
            analysis = step1_analyze(source, project)
            
            # Step 2: 生成
            written = step2_generate(source, analysis, project)
            all_written.extend(written)
            
            # 标记已编译
            if args.incremental:
                content = source.read_text(encoding='utf-8')
                cache = source.parent / f".{source.stem}.compiled"
                cache.write_text(compute_hash(content))
                
        except Exception as e:
            print(f"[compile:error] {source.name}: {e}")
    
    print(f"\n[compile] 完成: 共处理 {len(sources)} 个文档，生成 {len(all_written)} 个 wiki 页面")


def main():
    parser = argparse.ArgumentParser(description='LLM Wiki Compile')
    parser.add_argument('--project', required=True, help='LLM Wiki 项目目录')
    parser.add_argument('--source', help='指定源文件（默认处理 raw/ 下所有）')
    parser.add_argument('--incremental', action='store_true', help='增量模式：跳过已编译文件')
    
    args = parser.parse_args()
    
    try:
        compile(args)
    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
