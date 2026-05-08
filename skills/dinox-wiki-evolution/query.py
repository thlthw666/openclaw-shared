#!/usr/bin/env python3
"""
Dinox LLM Wiki - 多相位 Query 查询模块

功能:
- Phase 1: Navigate - 读取 index.md 确定查询方向
- Phase 2: Retrieve - 关键词搜索 + wikilinks 图谱遍历
- Phase 3: Synthesize - LLM 合成答案 + 来源标记

参考: nashsu/llm_wiki 的查询管道设计
"""

import json
import re
import subprocess
import os
from typing import List, Dict, Any, Optional

# ============== 配置 ==============
LLM_API_URL = os.environ.get("LLM_API_URL", "http://localhost:11434/api/generate")
LLM_MODEL = os.environ.get("LLM_MODEL", "qwen2.5:7b")
DINO_BOX_ID = os.environ.get("DINO_BOX_ID", "019d3dd9-30ce-76c1-9597-af7ef984be61")

# ============== Phase 1: Navigate ==============
def navigate(question: str) -> List[str]:
    """
    读取 index.md，了解 wiki 结构，确定查询方向。
    
    Args:
        question: 用户问题
        
    Returns:
        查询方向列表
    """
    directions = []
    
    # 读取 index.md
    index_content = read_index()
    
    if not index_content:
        return ["general"]
    
    # 简单关键词匹配
    question_lower = question.lower()
    
    # 实体类型关键词
    type_keywords = {
        "concept": ["概念", "定义", "理论", "原理", "方法"],
        "person": ["人物", "人", "谁", "作者", "开发者"],
        "project": ["项目", "系统", "产品"],
        "tool": ["工具", "软件", "框架", "库"],
        "decision": ["决策", "决定", "选择", "方案"],
        "query": ["问题", "怎么", "如何", "为什么", "什么"],
    }
    
    for entity_type, keywords in type_keywords.items():
        if any(kw in question_lower for kw in keywords):
            directions.append(entity_type)
    
    if not directions:
        directions.append("general")
    
    return directions


def read_index() -> Optional[str]:
    """读取 index.md"""
    try:
        # 尝试从 wiki/ 目录读取
        wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
        index_path = os.path.join(wiki_dir, "index.md")
        
        if os.path.exists(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return f.read()
    except Exception as e:
        print(f"读取 index.md 失败: {e}")
    
    return None


# ============== Phase 2: Retrieve ==============
def retrieve(question: str, directions: List[str], max_results: int = 10) -> List[Dict[str, Any]]:
    """
    关键词搜索 + wikilinks 图谱遍历 + 读取相关页面。
    
    Args:
        question: 用户问题
        directions: 查询方向
        max_results: 最大返回结果数
        
    Returns:
        检索结果列表
    """
    results = []
    
    # Step 1: 搜索 wiki 页面
    search_results = search_wiki_pages(question, max_results)
    results.extend(search_results)
    
    # Step 2: 如果有结果，遍历 wikilinks
    if results:
        graph_results = expand_via_wikilinks(results[:3], max_results=5)
        results.extend(graph_results)
    
    # Step 3: 去重
    seen = set()
    unique_results = []
    for r in results:
        if r["page_id"] not in seen:
            seen.add(r["page_id"])
            unique_results.append(r)
    
    return unique_results[:max_results]


def search_wiki_pages(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """使用 Dinox 搜索 wiki 页面"""
    results = []
    
    try:
        # 使用 dino note search
        cmd = [
            "dino", "note", "search",
            query,
            "--boxes", DINO_BOX_ID,
            "--limit", str(limit),
            "--offset", "0",
            "--format", "json",
            "--offline"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and result.stdout:
            notes = json.loads(result.stdout)
            for note in notes:
                results.append({
                    "page_id": note.get("id", ""),
                    "title": note.get("title", ""),
                    "content": note.get("content", "")[:500],  # 截断
                    "relevance_score": 1.0,
                    "source": "keyword"
                })
    except Exception as e:
        print(f"搜索失败: {e}")
    
    # 如果 Dinox 搜索失败，回退到本地文件搜索
    if not results:
        results = search_local_wiki(query, limit)
    
    return results


def search_local_wiki(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """本地文件搜索（回退方案）"""
    results = []
    wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
    
    if not os.path.exists(wiki_dir):
        return results
    
    query_lower = query.lower()
    
    for root, dirs, files in os.walk(wiki_dir):
        for filename in files:
            if not filename.endswith(".md"):
                continue
            
            filepath = os.path.join(root, filename)
            
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                # 简单关键词匹配
                if query_lower in content.lower():
                    # 提取标题
                    title = filename.replace("_schema.md", "").replace(".md", "")
                    if title.startswith("_"):
                        continue
                    
                    results.append({
                        "page_id": filename,
                        "title": title,
                        "content": content[:500],
                        "relevance_score": 1.0,
                        "source": "keyword"
                    })
            except Exception:
                continue
    
    return results[:limit]


def expand_via_wikilinks(seed_pages: List[Dict], max_results: int = 5) -> List[Dict[str, Any]]:
    """通过 wikilinks 图谱扩展"""
    results = []
    wiki_dir = os.path.join(os.path.dirname(__file__), "wiki")
    
    # 收集所有 wikilinks
    all_links = {}
    
    for seed in seed_pages:
        page_id = seed["page_id"]
        filepath = os.path.join(wiki_dir, page_id)
        
        if not os.path.exists(filepath):
            continue
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            # 提取 wikilinks [[link]]
            links = re.findall(r'\[\[([^\]]+)\]\]', content)
            
            for link in links:
                if link not in all_links:
                    all_links[link] = 0
                all_links[link] += 1
        except Exception:
            continue
    
    # 按链接次数排序
    sorted_links = sorted(all_links.items(), key=lambda x: x[1], reverse=True)
    
    for link, count in sorted_links[:max_results]:
        link_file = link + ".md"
        filepath = os.path.join(wiki_dir, link_file)
        
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                results.append({
                    "page_id": link_file,
                    "title": link,
                    "content": content[:500],
                    "relevance_score": count * 0.5,
                    "source": "graph"
                })
            except Exception:
                continue
    
    return results


# ============== Phase 3: Synthesize ==============
def synthesize(question: str, retrieved_content: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    LLM 合成答案，标记来源，判断是否归档。
    
    Args:
        question: 用户问题
        retrieved_content: 检索结果
        
    Returns:
        答案字典
    """
    if not retrieved_content:
        return {
            "text": "抱歉，知识库中暂无相关内容。",
            "confidence": "low",
            "should_archive": False,
            "related_questions": []
        }
    
    # 构建上下文
    context = "以下是检索到的相关内容：\n\n"
    
    for i, item in enumerate(retrieved_content, 1):
        context += f"【{i}】{item['title']}\n"
        context += f"{item['content'][:300]}...\n\n"
    
    context += f"\n用户问题: {question}\n"
    context += "请基于以上内容回答问题，并标注来源（如：【1】表示来自第1条）。"
    
    # 调用 LLM
    try:
        answer_text = call_llm(context)
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        answer_text = generate_fallback_answer(question, retrieved_content)
    
    # 判断是否应该归档
    should_archive = len(retrieved_content) >= 3
    
    # 生成相关问题
    related = generate_related_questions(question, retrieved_content)
    
    return {
        "text": answer_text,
        "confidence": "high" if len(retrieved_content) >= 3 else "medium",
        "should_archive": should_archive,
        "related_questions": related
    }


def call_llm(prompt: str) -> str:
    """调用 LLM API"""
    payload = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        import requests
        response = requests.post(LLM_API_URL, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "")
    except Exception as e:
        print(f"LLM API 调用失败: {e}")
    
    raise Exception("LLM 调用失败")


def generate_fallback_answer(question: str, retrieved_content: List[Dict]) -> str:
    """回退答案生成（当 LLM 不可用时）"""
    if not retrieved_content:
        return "抱歉，知识库中暂无相关内容。"
    
    answer = f"根据知识库中的信息，关于「{question}」，以下是相关结果：\n\n"
    
    for i, item in enumerate(retrieved_content, 1):
        answer += f"【{i}】{item['title']}\n"
        answer += f"{item['content'][:200]}...\n\n"
    
    answer += "\n提示: 以上为检索结果，如需更详细的答案请配置 LLM API。"
    
    return answer


def generate_related_questions(original_question: str, retrieved_content: List[Dict]) -> List[str]:
    """生成相关问题"""
    related = []
    
    # 从检索结果的标题中提取相关问题
    for item in retrieved_content[:3]:
        title = item.get("title", "")
        if title:
            related.append(f"关于「{title}」的详细信息")
    
    return related[:3]


# ============== 主入口 ==============
def query(question: str, max_results: int = 10, archive: bool = False) -> Dict[str, Any]:
    """
    主入口：查询 Wiki。
    
    Args:
        question: 用户问题
        max_results: 最大返回结果数
        archive: 是否强制归档
        
    Returns:
        查询结果
    """
    # Phase 1: Navigate
    directions = navigate(question)
    
    # Phase 2: Retrieve
    results = retrieve(question, directions, max_results)
    
    # Phase 3: Synthesize
    answer = synthesize(question, results)
    
    # 如果应该归档，创建 queries/ 页面
    if answer["should_archive"] or archive:
        archive_query(question, answer, results)
    
    return {
        "question": question,
        "directions": directions,
        "results": results,
        "answer": answer
    }


def archive_query(question: str, answer: Dict, results: List[Dict]) -> bool:
    """归档查询到 queries/ 目录"""
    try:
        # 创建查询归档
        query_id = f"query_{hash(question) % 100000}"
        
        # 准备内容
        content = f"""---
type: query
created: {get_timestamp()}
ask_count: 1
first_asked: {get_timestamp()}
last_asked: {get_timestamp()}
---

# Q: {question}

## 最终答案
{answer['text']}

## 答案来源
"""
        
        for i, r in enumerate(results, 1):
            content += f"- 【{i}】[[{r['title']}]]\n"
        
        content += f"""
## 回答历史
| 日期 | 答案 | 来源 |
|------|------|------|
| {get_timestamp()} | {answer['text'][:100]}... | {len(results)} pages |

## 相关问题
"""
        
        for q in answer.get("related_questions", []):
            content += f"- {q}\n"
        
        # 写入文件
        queries_dir = os.path.join(os.path.dirname(__file__), "wiki", "queries")
        os.makedirs(queries_dir, exist_ok=True)
        
        filepath = os.path.join(queries_dir, f"{query_id}.md")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"已归档查询: {query_id}")
        return True
        
    except Exception as e:
        print(f"归档失败: {e}")
        return False


def get_timestamp() -> str:
    """获取当前时间戳"""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ============== CLI 入口 ==============
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Dinox LLM Wiki Query")
    parser.add_argument("question", help="查询问题")
    parser.add_argument("--max-results", "-n", type=int, default=10, help="最大结果数")
    parser.add_argument("--archive", "-a", action="store_true", help="强制归档")
    
    args = parser.parse_args()
    
    result = query(args.question, args.max_results, args.archive)
    
    print(f"\n问题: {result['question']}")
    print(f"方向: {', '.join(result['directions'])}")
    print(f"\n答案:\n{result['answer']['text']}")
    print(f"\n置信度: {result['answer']['confidence']}")
    print(f"结果数: {len(result['results'])}")
    
    if result['answer']['should_archive']:
        print("\n📌 已自动归档此查询")
