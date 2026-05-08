#!/usr/bin/env python3
"""
Dinox LLM Wiki - Ingest Module

两步 CoT Ingest 链路：
1. Step 1: Analyze - 分析原始素材，提取关键实体，识别连接点，发现矛盾
2. Step 2: Generate - 基于分析结果，生成/更新 Wiki 页面

依赖:
- dino CLI 工具
- LLM API（通过环境变量配置）
- requests（获取 URL 内容）
- beautifulsoup4（解析 HTML）
"""

import os
import sys
import json
import hashlib
import subprocess
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import requests
from bs4 import BeautifulSoup


# ============================================================================
# 配置
# ============================================================================

# Dinox 配置
DINOX_WIKI_BOX_ID = "019d3dd9-30ce-76c1-9597-af7ef984be61"  # 六代理共享知识库
DINOX_PENDING_BOX_ID = "019d700b-1161-77a2-bf37-67c4a046014e"  # 待审区

# LLM 配置（从环境变量读取）
LLM_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
LLM_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")

# 缓存目录
CACHE_DIR = Path.home() / ".openclaw" / "cache" / "dinox_wiki"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================================
# 工具函数
# ============================================================================

def fetch_content(url_or_path: str) -> Tuple[str, str]:
    """
    获取原始内容（从 URL 或本地文件）
    
    返回: (content, title)
    """
    if url_or_path.startswith("http://") or url_or_path.startswith("https://"):
        # 从 URL 获取
        try:
            response = requests.get(url_or_path, timeout=30)
            response.raise_for_status()
            
            # 解析 HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 提取标题
            title = soup.find('title')
            title = title.get_text().strip() if title else url_or_path
            
            # 提取正文（简单实现，可以用 Readability.js 增强）
            # 移除 script 和 style 标签
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 获取文本
            content = soup.get_text()
            
            # 清理空白
            lines = (line.strip() for line in content.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            content = '\n'.join(chunk for chunk in chunks if chunk)
            
            return content, title
            
        except Exception as e:
            raise RuntimeError(f"Failed to fetch URL: {e}")
    
    else:
        # 从本地文件读取
        path = Path(url_or_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {url_or_path}")
        
        content = path.read_text(encoding='utf-8')
        title = path.stem
        
        return content, title


def compute_content_hash(content: str) -> str:
    """计算内容的 SHA256 哈希（用于增量缓存）"""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def load_cache(cache_key: str) -> Optional[Dict]:
    """从缓存加载分析结果"""
    cache_file = CACHE_DIR / f"{cache_key}.json"
    if cache_file.exists():
        try:
            return json.loads(cache_file.read_text())
        except Exception:
            return None
    return None


def save_cache(cache_key: str, data: Dict):
    """保存分析结果到缓存"""
    cache_file = CACHE_DIR / f"{cache_key}.json"
    cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2))


def call_llm(prompt: str, system_prompt: str = "") -> str:
    """
    调用 LLM API
    
    返回: LLM 响应文本
    """
    if not LLM_API_KEY:
        raise RuntimeError("LLM_API_KEY not set in environment")
    
    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(
            f"{LLM_API_BASE}/chat/completions",
            headers=headers,
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
        
    except Exception as e:
        raise RuntimeError(f"LLM API call failed: {e}")


def get_wiki_state() -> Dict:
    """
    获取当前 Wiki 状态（已有实体、决策、摘要）
    
    使用 dino note list 获取所有笔记
    """
    try:
        # 获取正式库的所有笔记
        result = subprocess.run(
            ["dino", "note", "list", "--boxes", DINOX_WIKI_BOX_ID, "--format", "json"],
            capture_output=True,
            text=True,
            check=True
        )
        
        notes = json.loads(result.stdout)
        
        # 分类整理
        entities = []
        decisions = []
        summaries = []
        
        for note in notes:
            title = note.get("title", "")
            note_id = note.get("id", "")
            
            # 简单分类（基于标题前缀或内容）
            if title.startswith("[Entity]") or "entity" in title.lower():
                entities.append({"id": note_id, "title": title})
            elif title.startswith("[Decision]") or "decision" in title.lower():
                decisions.append({"id": note_id, "title": title})
            elif title.startswith("[Summary]") or "summary" in title.lower():
                summaries.append({"id": note_id, "title": title})
        
        return {
            "entities": entities,
            "decisions": decisions,
            "summaries": summaries
        }
        
    except subprocess.CalledProcessError as e:
        print(f"Warning: Failed to get wiki state: {e}", file=sys.stderr)
        return {"entities": [], "decisions": [], "summaries": []}
    except Exception as e:
        print(f"Warning: Failed to parse wiki state: {e}", file=sys.stderr)
        return {"entities": [], "decisions": [], "summaries": []}


def create_note(title: str, content: str, box_id: str = DINOX_WIKI_BOX_ID) -> str:
    """
    创建 Dinox 笔记
    
    返回: note_id
    """
    try:
        result = subprocess.run(
            ["dino", "note", "create", "--boxes", box_id, "--title", title],
            input=content,
            capture_output=True,
            text=True,
            check=True
        )
        
        # 解析输出获取 note_id
        # 假设输出格式: "Created note: <note_id>"
        output = result.stdout.strip()
        if "Created note:" in output:
            note_id = output.split("Created note:")[-1].strip()
            return note_id
        else:
            # 如果无法解析，返回空字符串
            return ""
        
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to create note: {e}")


def update_note(note_id: str, content: str):
    """更新 Dinox 笔记"""
    try:
        subprocess.run(
            ["dino", "note", "update", note_id],
            input=content,
            capture_output=True,
            text=True,
            check=True
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to update note: {e}")


def append_to_log(log_entry: str):
    """追加日志到 log.md"""
    # 这里简化实现，直接打印到 stdout
    # 实际应该写入到 Dinox 的 log.md 笔记
    print(f"[LOG] {log_entry}")


# ============================================================================
# Step 1: Analyze
# ============================================================================

def analyze(raw_content: str, raw_title: str, existing_wiki_state: Dict) -> Dict:
    """
    Step 1: 分析原始素材
    
    输入:
    - raw_content: 原始素材内容
    - raw_title: 原始素材标题
    - existing_wiki_state: 当前 wiki 状态
    
    输出:
    - analysis: dict, 包含:
      - key_entities: list[dict], 关键实体列表
      - connections: list[str], 与现有 wiki 的连接点
      - contradictions: list[str], 发现的矛盾点
      - structure_suggestions: str, Wiki 结构建议
      - affected_pages: list[str], 需要更新的页面列表
      - summary: str, 素材摘要
    """
    
    # 构建 prompt
    system_prompt = """你是一个知识管理专家。你的任务是分析原始素材，提取关键信息，并识别与现有 Wiki 的连接点和矛盾点。"""
    
    prompt = f"""分析以下素材，提取关键信息。

素材标题: {raw_title}

素材内容:
{raw_content[:4000]}  # 限制长度避免超出 token 限制

当前 Wiki 状态:
- 已有实体: {json.dumps(existing_wiki_state['entities'], ensure_ascii=False)}
- 已有决策: {json.dumps(existing_wiki_state['decisions'], ensure_ascii=False)}
- 已有摘要: {json.dumps(existing_wiki_state['summaries'], ensure_ascii=False)}

请分析并返回 JSON 格式:
{{
  "key_entities": [
    {{"name": "实体名称", "type": "concept|person|project|tool", "definition": "一句话定义"}}
  ],
  "connections": ["与现有 wiki 的连接点描述"],
  "contradictions": ["发现的矛盾点描述"],
  "structure_suggestions": "Wiki 结构建议（是否需要新建页面）",
  "affected_pages": ["需要更新的页面 ID 或标题"],
  "summary": "素材摘要（一段话）"
}}

只返回 JSON，不要其他文字。"""
    
    # 调用 LLM
    response = call_llm(prompt, system_prompt)
    
    # 解析 JSON
    try:
        # 尝试提取 JSON（可能被包裹在 ```json ... ``` 中）
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            json_str = response.split("```")[1].split("```")[0].strip()
        else:
            json_str = response.strip()
        
        analysis = json.loads(json_str)
        return analysis
        
    except Exception as e:
        raise RuntimeError(f"Failed to parse analysis result: {e}\nResponse: {response}")


# ============================================================================
# Step 2: Generate
# ============================================================================

def generate(analysis: Dict, raw_content: str, raw_title: str) -> Dict:
    """
    Step 2: 基于分析结果，生成/更新 Wiki 页面
    
    输入:
    - analysis: Step 1 的分析结果
    - raw_content: 原始素材内容
    - raw_title: 原始素材标题
    
    输出:
    - result: dict, 包含:
      - new_pages: list[dict], 需要创建的页面
      - pages_to_update: list[dict], 需要更新的页面
      - wikilinks: list[tuple], 需要建立的链接关系
      - index_entries: list[str], 需要添加到 index.md 的条目
      - log_entry: str, 需要追加到 log.md 的日志
    """
    
    # 构建 prompt
    system_prompt = """你是一个知识管理专家。你的任务是基于分析结果，生成或更新 Wiki 页面。"""
    
    prompt = f"""基于分析结果，生成/更新 Wiki 页面。

素材标题: {raw_title}

分析结果:
{json.dumps(analysis, ensure_ascii=False, indent=2)}

原始素材摘要:
{raw_content[:2000]}

请生成 JSON 格式:
{{
  "new_pages": [
    {{
      "title": "页面标题",
      "type": "entity|decision|summary",
      "content": "页面内容（Markdown 格式）"
    }}
  ],
  "pages_to_update": [
    {{
      "page_id": "页面 ID 或标题",
      "update_content": "需要追加或更新的内容"
    }}
  ],
  "wikilinks": [
    ["源页面", "目标页面", "关系描述"]
  ],
  "index_entries": [
    "需要添加到 index.md 的条目"
  ],
  "log_entry": "需要追加到 log.md 的日志（一行）"
}}

只返回 JSON，不要其他文字。"""
    
    # 调用 LLM
    response = call_llm(prompt, system_prompt)
    
    # 解析 JSON
    try:
        # 尝试提取 JSON
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            json_str = response.split("```")[1].split("```")[0].strip()
        else:
            json_str = response.strip()
        
        result = json.loads(json_str)
        return result
        
    except Exception as e:
        raise RuntimeError(f"Failed to parse generation result: {e}\nResponse: {response}")


# ============================================================================
# 主入口
# ============================================================================

def ingest(url_or_path: str, raw_type: str = 'article', dry_run: bool = False) -> Dict:
    """
    主入口：摄入素材到 Wiki
    
    流程:
    1. 获取 raw content（从 URL 或本地文件）
    2. 检查缓存（基于 SHA256）
    3. Step 1: Analyze
    4. Step 2: Generate
    5. 创建/更新页面
    6. 更新 index.md
    7. 追加 log.md
    
    参数:
    - url_or_path: URL 或本地文件路径
    - raw_type: 素材类型（article/tweet/doc/meeting）
    - dry_run: 是否只预览不执行
    
    返回:
    - result: dict, 包含执行结果
    """
    
    print(f"[Ingest] Starting ingest: {url_or_path}")
    
    # 1. 获取 raw content
    print("[Ingest] Fetching content...")
    raw_content, raw_title = fetch_content(url_or_path)
    print(f"[Ingest] Fetched: {raw_title} ({len(raw_content)} chars)")
    
    # 2. 检查缓存
    content_hash = compute_content_hash(raw_content)
    cache_key = f"analyze_{content_hash}"
    
    cached_analysis = load_cache(cache_key)
    if cached_analysis:
        print("[Ingest] Using cached analysis")
        analysis = cached_analysis
    else:
        # 3. Step 1: Analyze
        print("[Ingest] Step 1: Analyzing...")
        existing_wiki_state = get_wiki_state()
        analysis = analyze(raw_content, raw_title, existing_wiki_state)
        
        # 保存到缓存
        save_cache(cache_key, analysis)
        print(f"[Ingest] Analysis complete: {len(analysis.get('key_entities', []))} entities found")
    
    # 4. Step 2: Generate
    print("[Ingest] Step 2: Generating...")
    generation = generate(analysis, raw_content, raw_title)
    print(f"[Ingest] Generation complete: {len(generation.get('new_pages', []))} new pages")
    
    if dry_run:
        print("\n[Ingest] DRY RUN - Preview:")
        print(json.dumps({
            "analysis": analysis,
            "generation": generation
        }, ensure_ascii=False, indent=2))
        return {"status": "dry_run", "analysis": analysis, "generation": generation}
    
    # 5. 创建/更新页面
    print("[Ingest] Creating/updating pages...")
    created_pages = []
    
    for page in generation.get('new_pages', []):
        title = page.get('title', 'Untitled')
        content = page.get('content', '')
        
        try:
            note_id = create_note(title, content)
            created_pages.append({"title": title, "note_id": note_id})
            print(f"[Ingest] Created: {title}")
        except Exception as e:
            print(f"[Ingest] Failed to create {title}: {e}", file=sys.stderr)
    
    for page in generation.get('pages_to_update', []):
        page_id = page.get('page_id', '')
        update_content = page.get('update_content', '')
        
        try:
            update_note(page_id, update_content)
            print(f"[Ingest] Updated: {page_id}")
        except Exception as e:
            print(f"[Ingest] Failed to update {page_id}: {e}", file=sys.stderr)
    
    # 6. 追加 log.md
    log_entry = generation.get('log_entry', '')
    if log_entry:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        append_to_log(f"I: {timestamp} | {raw_title} | {log_entry}")
    
    print("[Ingest] Complete!")
    
    return {
        "status": "success",
        "analysis": analysis,
        "generation": generation,
        "created_pages": created_pages
    }


# ============================================================================
# CLI
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="Dinox LLM Wiki - Ingest Module")
    parser.add_argument("url_or_path", help="URL or local file path")
    parser.add_argument("--raw-type", default="article", 
                       choices=["article", "tweet", "doc", "meeting"],
                       help="Raw material type")
    parser.add_argument("--dry-run", action="store_true",
                       help="Preview only, do not execute")
    
    args = parser.parse_args()
    
    try:
        result = ingest(args.url_or_path, args.raw_type, args.dry_run)
        print("\n[Result]")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
    except Exception as e:
        print(f"[Error] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
