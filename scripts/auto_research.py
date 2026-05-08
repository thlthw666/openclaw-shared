#!/usr/bin/env python3
"""
自动深度研究引擎

功能：
1. 发现技能盲区（基于 evolve_v2.py --detect-gaps）
2. 生成搜索查询（基于盲区主题）
3. 调用 Tavily 搜索
4. 自动入库（投喂到对应技能）

工作流：
盲区检测 → 查询生成 → Tavily 搜索 → 内容提取 → 自动入库

基于 LLM Wiki 的核心理念：
- 主动发现知识盲区
- 自动补充缺失知识
- 持续进化技能库
"""

import json
import os
import subprocess
from pathlib import Path
from typing import List, Dict, Tuple
import requests

# 配置
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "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")
TAVILY_BASE_URL = os.getenv("TAVILY_BASE_URL", "https://api.tavily.com")
SKILLS_DIR = Path.home() / ".openclaw" / "skills"
EVOLVE_SCRIPT = SKILLS_DIR / "skill-wiki-evolver" / "scripts" / "evolve_v2.py"

def detect_gaps(skill_name: str) -> List[Dict]:
    """检测技能盲区"""
    if not EVOLVE_SCRIPT.exists():
        raise FileNotFoundError(f"evolve_v2.py not found: {EVOLVE_SCRIPT}")
    
    # 调用 evolve_v2.py --detect-gaps
    result = subprocess.run(
        ["python3", str(EVOLVE_SCRIPT), skill_name, "--detect-gaps"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        raise RuntimeError(f"Gap detection failed: {result.stderr}")
    
    # 解析输出（假设输出 JSON 格式）
    try:
        gaps = json.loads(result.stdout)
        return gaps
    except json.JSONDecodeError:
        # 如果不是 JSON，尝试解析文本
        gaps = []
        for line in result.stdout.split('\n'):
            if line.strip().startswith('- '):
                gaps.append({"topic": line.strip()[2:], "priority": "medium"})
        return gaps

def generate_search_queries(gap: Dict) -> List[str]:
    """生成搜索查询"""
    topic = gap.get("topic", "")
    
    # 基础查询
    queries = [topic]
    
    # 扩展查询（添加上下文）
    queries.append(f"{topic} 最佳实践")
    queries.append(f"{topic} 教程")
    queries.append(f"{topic} 案例")
    
    return queries

def search_with_tavily(query: str, max_results: int = 3) -> List[Dict]:
    """使用 Tavily 搜索"""
    url = f"{TAVILY_BASE_URL}/search"
    
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "max_results": max_results,
        "search_depth": "advanced",
        "include_answer": True,
        "include_raw_content": False
    }
    
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    data = response.json()
    return data.get("results", [])

def extract_content(search_results: List[Dict]) -> str:
    """提取搜索结果内容"""
    content_parts = []
    
    for result in search_results:
        title = result.get("title", "")
        url = result.get("url", "")
        snippet = result.get("content", "")
        
        content_parts.append(f"## {title}\n\n来源: {url}\n\n{snippet}\n")
    
    return "\n".join(content_parts)

def ingest_to_skill(skill_name: str, content: str, source_url: str = None):
    """自动入库到技能"""
    if not EVOLVE_SCRIPT.exists():
        raise FileNotFoundError(f"evolve_v2.py not found: {EVOLVE_SCRIPT}")
    
    # 创建临时文件
    temp_file = Path("/tmp") / f"auto_research_{skill_name}.md"
    
    with open(temp_file, 'w', encoding='utf-8') as f:
        if source_url:
            f.write(f"来源: {source_url}\n\n")
        f.write(content)
    
    # 调用 evolve_v2.py 入库
    result = subprocess.run(
        ["python3", str(EVOLVE_SCRIPT), skill_name, "--ingest", str(temp_file)],
        capture_output=True,
        text=True
    )
    
    # 清理临时文件
    temp_file.unlink()
    
    if result.returncode != 0:
        raise RuntimeError(f"Ingestion failed: {result.stderr}")
    
    return result.stdout

def auto_research(skill_name: str, max_gaps: int = 3, dry_run: bool = False):
    """自动深度研究"""
    print(f"🔍 开始自动研究: {skill_name}\n")
    
    # Step 1: 检测盲区
    print("📊 检测盲区...")
    gaps = detect_gaps(skill_name)
    
    if not gaps:
        print("✅ 未发现盲区")
        return
    
    print(f"发现 {len(gaps)} 个盲区:\n")
    for i, gap in enumerate(gaps[:max_gaps], 1):
        print(f"{i}. {gap.get('topic', 'Unknown')}")
    print()
    
    # Step 2: 对每个盲区进行研究
    for i, gap in enumerate(gaps[:max_gaps], 1):
        topic = gap.get("topic", "")
        print(f"🔬 研究盲区 {i}/{min(len(gaps), max_gaps)}: {topic}")
        
        # Step 2.1: 生成搜索查询
        queries = generate_search_queries(gap)
        print(f"   生成 {len(queries)} 个搜索查询")
        
        # Step 2.2: 搜索
        all_results = []
        for query in queries[:2]:  # 只用前 2 个查询
            print(f"   搜索: {query}")
            try:
                results = search_with_tavily(query, max_results=2)
                all_results.extend(results)
            except Exception as e:
                print(f"   ⚠️ 搜索失败: {e}")
        
        if not all_results:
            print(f"   ❌ 未找到相关内容\n")
            continue
        
        print(f"   找到 {len(all_results)} 条结果")
        
        # Step 2.3: 提取内容
        content = extract_content(all_results)
        
        # Step 2.4: 入库
        if dry_run:
            print(f"   [DRY RUN] 跳过入库\n")
        else:
            try:
                print(f"   📥 入库...")
                ingest_to_skill(skill_name, content, source_url=all_results[0].get("url"))
                print(f"   ✅ 入库成功\n")
            except Exception as e:
                print(f"   ❌ 入库失败: {e}\n")
    
    print(f"🎉 自动研究完成！")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="自动深度研究引擎")
    parser.add_argument("skill_name", help="技能名称")
    parser.add_argument("--max-gaps", type=int, default=3, help="最大盲区数量")
    parser.add_argument("--dry-run", action="store_true", help="试运行（不实际入库）")
    
    args = parser.parse_args()
    
    try:
        auto_research(args.skill_name, max_gaps=args.max_gaps, dry_run=args.dry_run)
    except Exception as e:
        print(f"❌ 错误: {e}")
        exit(1)
