#!/usr/bin/env python3
"""
Skill Search V2 - 多相位检索

基于 LLM Wiki 的核心算法：
- Phase 1: 关键词搜索（中文双字符分词）
- Phase 1.5: RRF 融合（Token + Vector）
- Phase 2: 图谱扩展（基于四信号）
- Phase 3: 综合排序

源代码: https://github.com/nashsu/llm_wiki/blob/main/src/lib/search.ts
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Tuple, Set

# 停用词（与 LLM Wiki 完全一致）
STOP_WORDS = {
    "的", "是", "了", "什么", "在", "有", "和", "与", "对", "从",
    "the", "is", "a", "an", "what", "how", "are", "was", "were",
    "do", "does", "did", "be", "been", "being", "have", "has", "had",
    "it", "its", "in", "on", "at", "to", "for", "of", "with", "by",
    "this", "that", "these", "those",
}

# 评分权重（与 LLM Wiki 完全一致）
FILENAME_EXACT_BONUS = 200
PHRASE_IN_TITLE_BONUS = 50
PHRASE_IN_CONTENT_PER_OCC = 20
MAX_PHRASE_OCC_COUNTED = 10
TITLE_TOKEN_WEIGHT = 5
CONTENT_TOKEN_WEIGHT = 1

# RRF 参数（与 LLM Wiki 完全一致）
RRF_K = 60

def tokenize_query(query: str) -> List[str]:
    """中文双字符分词（与 LLM Wiki 完全一致）"""
    # 分词
    raw_tokens = re.split(r'[\s,，。！？、；：""''（）()\-_/\\·~～…]+', query.lower())
    raw_tokens = [t for t in raw_tokens if len(t) > 1 and t not in STOP_WORDS]
    
    tokens = []
    
    for token in raw_tokens:
        # 检查是否包含中文字符
        has_cjk = bool(re.search(r'[\u4e00-\u9fff\u3400-\u4dbf]', token))
        
        if has_cjk and len(token) > 2:
            # 中文：双字符分词 + 单字符
            # "知识库" → ["知识", "识库", "知", "识", "库"]
            chars = list(token)
            
            # 双字符
            for i in range(len(chars) - 1):
                tokens.append(chars[i] + chars[i + 1])
            
            # 单字符
            for ch in chars:
                if ch not in STOP_WORDS:
                    tokens.append(ch)
            
            # 原始词
            tokens.append(token)
        else:
            tokens.append(token)
    
    # 去重
    return list(set(tokens))

def count_occurrences(haystack: str, needle: str) -> int:
    """计算子串出现次数"""
    if not needle:
        return 0
    
    count = 0
    pos = 0
    haystack_lower = haystack.lower()
    needle_lower = needle.lower()
    
    while True:
        idx = haystack_lower.find(needle_lower, pos)
        if idx == -1:
            break
        count += 1
        pos = idx + len(needle_lower)
    
    return count

def keyword_search(query: str, skills: Dict[str, Dict]) -> List[Tuple[str, float]]:
    """Phase 1: 关键词搜索"""
    tokens = tokenize_query(query)
    query_lower = query.lower()
    
    results = []
    
    for skill_id, skill_data in skills.items():
        skill_name = skill_data.get("name", skill_id)
        skill_desc = skill_data.get("description", "")
        
        skill_name_lower = skill_name.lower()
        skill_desc_lower = skill_desc.lower()
        
        score = 0.0
        
        # 1. 文件名精确匹配
        if skill_id.lower() == query_lower or skill_name_lower == query_lower:
            score += FILENAME_EXACT_BONUS
        
        # 2. 标题包含短语
        if query_lower in skill_name_lower:
            score += PHRASE_IN_TITLE_BONUS
        
        # 3. 内容包含短语
        content_occ = count_occurrences(skill_desc, query)
        score += min(content_occ, MAX_PHRASE_OCC_COUNTED) * PHRASE_IN_CONTENT_PER_OCC
        
        # 4. Token 匹配
        for token in tokens:
            if token in skill_name_lower:
                score += TITLE_TOKEN_WEIGHT
            if token in skill_desc_lower:
                score += CONTENT_TOKEN_WEIGHT
        
        if score > 0:
            results.append((skill_id, score))
    
    # 按分数降序排序
    results.sort(key=lambda x: x[1], reverse=True)
    
    return results

def vector_search(query: str, skills: Dict[str, Dict]) -> List[Tuple[str, float]]:
    """Phase 1.5: 向量搜索（简化版，使用 Token 重叠作为相似度）"""
    query_tokens = set(tokenize_query(query))
    
    results = []
    
    for skill_id, skill_data in skills.items():
        skill_name = skill_data.get("name", skill_id)
        skill_desc = skill_data.get("description", "")
        
        skill_text = skill_name + " " + skill_desc
        skill_tokens = set(tokenize_query(skill_text))
        
        # 计算 Jaccard 相似度
        if not query_tokens or not skill_tokens:
            continue
        
        intersection = query_tokens & skill_tokens
        union = query_tokens | skill_tokens
        
        similarity = len(intersection) / len(union)
        
        if similarity > 0:
            results.append((skill_id, similarity))
    
    # 按相似度降序排序
    results.sort(key=lambda x: x[1], reverse=True)
    
    return results

def fuse_with_rrf(token_results: List[Tuple[str, float]], 
                  vector_results: List[Tuple[str, float]], 
                  k: int = RRF_K) -> List[Tuple[str, float]]:
    """RRF 融合（与 LLM Wiki 完全一致）"""
    scores = {}
    
    # Token 搜索排名
    for rank, (skill_id, _) in enumerate(token_results):
        rrf_score = 1.0 / (k + rank + 1)
        scores[skill_id] = scores.get(skill_id, 0.0) + rrf_score
    
    # Vector 搜索排名
    for rank, (skill_id, _) in enumerate(vector_results):
        rrf_score = 1.0 / (k + rank + 1)
        scores[skill_id] = scores.get(skill_id, 0.0) + rrf_score
    
    # 按融合分数排序
    fused = [(skill_id, score) for skill_id, score in scores.items()]
    fused.sort(key=lambda x: x[1], reverse=True)
    
    return fused

def expand_with_graph(initial_results: List[str], 
                     relevance_matrix: Dict[str, Dict[str, float]], 
                     max_hops: int = 2) -> Set[str]:
    """Phase 2: 图谱扩展（2 跳遍历）"""
    expanded = set(initial_results)
    
    for hop in range(max_hops):
        new_nodes = set()
        
        for node_id in expanded:
            if node_id not in relevance_matrix:
                continue
            
            # 获取相关技能（取前 3 个）
            related = relevance_matrix[node_id]
            top_related = sorted(related.items(), key=lambda x: x[1], reverse=True)[:3]
            
            for related_id, _ in top_related:
                new_nodes.add(related_id)
        
        expanded.update(new_nodes)
    
    return expanded

def search_skills_v2(query: str, max_results: int = 10, use_graph_expansion: bool = True) -> List[Dict]:
    """多相位检索（完整流程）"""
    # 加载技能数据
    skills = load_skills()
    
    # Phase 1: 关键词搜索
    token_results = keyword_search(query, skills)
    
    # Phase 1.5: 向量搜索
    vector_results = vector_search(query, skills)
    
    # RRF 融合
    fused_results = fuse_with_rrf(token_results, vector_results)
    
    # Phase 2: 图谱扩展（可选）
    if use_graph_expansion:
        relevance_matrix = load_relevance_matrix()
        initial_ids = [skill_id for skill_id, _ in fused_results[:max_results]]
        expanded_ids = expand_with_graph(initial_ids, relevance_matrix, max_hops=2)
        
        # 重新计算扩展节点的分数
        expanded_scores = {}
        for skill_id in expanded_ids:
            if skill_id in dict(fused_results):
                expanded_scores[skill_id] = dict(fused_results)[skill_id]
            else:
                # 新扩展的节点，给一个较低的分数
                expanded_scores[skill_id] = 0.01
        
        # 重新排序
        final_results = [(skill_id, score) for skill_id, score in expanded_scores.items()]
        final_results.sort(key=lambda x: x[1], reverse=True)
    else:
        final_results = fused_results
    
    # Phase 3: 构建返回结果
    output = []
    for skill_id, score in final_results[:max_results]:
        if skill_id not in skills:
            continue
        
        skill_data = skills[skill_id]
        output.append({
            "skill_id": skill_id,
            "name": skill_data.get("name", skill_id),
            "description": skill_data.get("description", ""),
            "category": skill_data.get("category", "other"),
            "score": score
        })
    
    return output

def load_skills() -> Dict[str, Dict]:
    """加载技能数据"""
    skills_dir = Path.home() / ".openclaw" / "skills"
    skills = {}
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        
        # 读取 SKILL.md
        with open(skill_md, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取 description
        description = ""
        match = re.search(r'description:\s*(.+)', content)
        if match:
            description = match.group(1).strip()
        
        # 读取 evolution.json
        evolution_file = skill_dir / "evolution.json"
        category = "other"
        if evolution_file.exists():
            with open(evolution_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                category = data.get("category", "other")
        
        skills[skill_dir.name] = {
            "name": skill_dir.name,
            "description": description,
            "category": category
        }
    
    return skills

def load_relevance_matrix() -> Dict[str, Dict[str, float]]:
    """加载相关性矩阵"""
    matrix_file = Path.home() / ".openclaw" / "shared-memory" / "skill-relevance-matrix.json"
    
    if not matrix_file.exists():
        return {}
    
    with open(matrix_file, 'r', encoding='utf-8') as f:
        return json.load(f)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Skill Search V2 - 多相位检索")
    parser.add_argument("query", help="搜索查询")
    parser.add_argument("--max-results", type=int, default=10, help="最大结果数")
    parser.add_argument("--no-graph", action="store_true", help="禁用图谱扩展")
    
    args = parser.parse_args()
    
    results = search_skills_v2(args.query, max_results=args.max_results, use_graph_expansion=not args.no_graph)
    
    print(f"🔍 搜索: {args.query}\n")
    
    if not results:
        print("❌ 未找到相关技能")
    else:
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['name']} ({result['category']})")
            print(f"   分数: {result['score']:.4f}")
            if result['description']:
                print(f"   描述: {result['description'][:80]}...")
            print()
