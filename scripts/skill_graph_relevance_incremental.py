#!/usr/bin/env python3
"""
Skill Graph Relevance - 四信号相关性计算（增量版）

核心功能：
1. 四信号相关性计算
2. 增量更新（只计算变化的技能对）
3. 缓存复用（基于 CocoIndex 增量计算思想）

基于 LLM Wiki 项目启发：https://github.com/nashsu/llm_wiki
"""

import hashlib
import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Set, Optional
from collections import defaultdict

# 导入增量计算引擎
sys.path.insert(0, str(Path.home() / ".openclaw" / "scripts"))
from incremental_cache import incremental, skill_wiki_state, IncrementalCache

# ============================================================================
# 配置
# ============================================================================

SKILLS_DIR = Path.home() / ".openclaw" / "skills"
MATRIX_FILE = Path.home() / ".openclaw" / "shared-memory" / "skill-relevance-matrix.json"

# 四信号权重（与 LLM Wiki 完全一致）
WEIGHTS = {
    "directLink": 3.0,       # 信号1: 显式引用
    "sourceOverlap": 4.0,    # 信号2: 来源重叠（最高权重）
    "commonNeighbor": 1.5,   # 信号3: Adamic-Adar 共同邻居
    "typeAffinity": 1.0,     # 信号4: 类型亲和
}

# ============================================================================
# 核心函数
# ============================================================================

def load_skills() -> Dict[str, Dict]:
    """加载所有技能数据"""
    skills = {}
    
    for skill_dir in SKILLS_DIR.iterdir():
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
        for line in content.split('\n'):
            if line.startswith('description:'):
                description = line.replace('description:', '').strip().strip("'\"")
                break
        
        # 读取 evolution.json
        evolution_file = skill_dir / "evolution.json"
        evolution_data = {}
        if evolution_file.exists():
            with open(evolution_file, 'r', encoding='utf-8') as f:
                evolution_data = json.load(f)
        
        skills[skill_dir.name] = {
            "name": skill_dir.name,
            "description": description,
            "category": evolution_data.get("category", "other"),
            "source_articles": evolution_data.get("source_articles", []),
            "dependencies": evolution_data.get("dependencies", []),
            "co_usage": evolution_data.get("co_usage", {}),
            "wiki_path": skill_dir / "wiki",
        }
    
    return skills


def calculate_source_overlap(skill_a: Dict, skill_b: Dict) -> float:
    """计算来源重叠分数"""
    sources_a = set(skill_a.get("source_articles", []))
    sources_b = set(skill_b.get("source_articles", []))
    
    if not sources_a or not sources_b:
        return 0.0
    
    overlap = sources_a & sources_b
    union = sources_a | sources_b
    
    # Jaccard 相似度
    return len(overlap) / len(union) if union else 0.0


def calculate_adamic_adar(skill_a: str, skill_b: str, graph: Dict[str, Set[str]]) -> float:
    """计算 Adamic-Adar 分数（共同邻居权重）"""
    if skill_a not in graph or skill_b not in graph:
        return 0.0
    
    neighbors_a = graph[skill_a]
    neighbors_b = graph[skill_b]
    
    common = neighbors_a & neighbors_b
    
    if not common:
        return 0.0
    
    # Adamic-Adar: 权重 = 1 / log(degree)
    score = 0.0
    for node in common:
        degree = len(graph.get(node, set()))
        if degree > 1:
            score += 1.0 / (hashlib.log2(degree + 1))
    
    return score


def calculate_type_affinity(skill_a: Dict, skill_b: Dict) -> float:
    """计算类型亲和分数"""
    cat_a = skill_a.get("category", "other")
    cat_b = skill_b.get("category", "other")
    
    if cat_a == cat_b:
        return 1.0
    
    # 相关类别
    related_categories = {
        "browser-automation": ["workflow-automation", "document-generation"],
        "data-analysis": ["knowledge-management", "workflow-automation"],
        "knowledge-management": ["data-analysis", "document-generation"],
        "document-generation": ["knowledge-management", "browser-automation"],
        "workflow-automation": ["browser-automation", "data-analysis"],
    }
    
    if cat_b in related_categories.get(cat_a, []):
        return 0.5
    
    return 0.0


def calculate_direct_link(skill_a: Dict, skill_b: Dict) -> float:
    """计算显式引用分数"""
    deps_a = skill_a.get("dependencies", [])
    deps_b = skill_b.get("dependencies", [])
    
    skill_a_name = skill_a.get("name", "")
    skill_b_name = skill_b.get("name", "")
    
    # 检查是否互相依赖
    if skill_b_name in deps_a or skill_a_name in deps_b:
        return 3.0
    
    return 0.0


def calculate_relevance(skill_a_id: str, skill_a: Dict, skill_b_id: str, skill_b: Dict, graph: Dict[str, Set[str]]) -> float:
    """计算两个技能的四信号相关性"""
    # 信号1: 显式引用
    direct_link = calculate_direct_link(skill_a, skill_b) * WEIGHTS["directLink"]
    
    # 信号2: 来源重叠
    source_overlap = calculate_source_overlap(skill_a, skill_b) * WEIGHTS["sourceOverlap"]
    
    # 信号3: Adamic-Adar
    adamic_adar = calculate_adamic_adar(skill_a_id, skill_b_id, graph) * WEIGHTS["commonNeighbor"]
    
    # 信号4: 类型亲和
    type_affinity = calculate_type_affinity(skill_a, skill_b) * WEIGHTS["typeAffinity"]
    
    # 综合分数
    total = direct_link + source_overlap + adamic_adar + type_affinity
    
    return total


def build_graph(skills: Dict[str, Dict]) -> Dict[str, Set[str]]:
    """构建技能关系图（用于 Adamic-Adar）"""
    graph = defaultdict(set)
    
    for skill_id, skill_data in skills.items():
        # 添加显式依赖边
        for dep in skill_data.get("dependencies", []):
            graph[skill_id].add(dep)
            graph[dep].add(skill_id)
        
        # 添加共同使用边
        for co_skill, count in skill_data.get("co_usage", {}).items():
            if count >= 3:  # 经常一起使用
                graph[skill_id].add(co_skill)
                graph[co_skill].add(skill_id)
    
    return graph


# ============================================================================
# 增量相关性计算
# ============================================================================

@incremental(state_fn=None, verbose=False)
def calculate_pair_relevance(
    skill_a_id: str,
    skill_a_data: Dict,
    skill_b_id: str,
    skill_b_data: Dict,
    graph_json: str  # 序列化后的图
) -> float:
    """
    计算单个技能对的相关性（带缓存）
    
    Args:
        skill_a_id: 技能A ID
        skill_a_data: 技能A 数据
        skill_b_id: 技能B ID
        skill_b_data: 技能B 数据
        graph_json: 序列化后的图
    
    Returns:
        相关性分数
    """
    graph = json.loads(graph_json)
    return calculate_relevance(skill_a_id, skill_a_data, skill_b_id, skill_b_data, graph)


def calculate_all_relevance_incremental(skills: Dict[str, Dict], force: bool = False) -> Dict[str, Dict[str, float]]:
    """
    增量计算所有技能对的相关性
    
    核心逻辑：
    1. 检查 matrix 文件的 mtime
    2. 如果 skills 目录没有变化，直接返回缓存
    3. 如果有变化，只重新计算变化的技能对
    
    Args:
        skills: 所有技能数据
        force: 是否强制全量计算
    
    Returns:
        相关性矩阵
    """
    # 检查是否需要重新计算
    if not force and MATRIX_FILE.exists():
        # 检查 skills 目录是否有变化
        skills_mtime = max(
            (d.stat().st_mtime for d in SKILLS_DIR.iterdir() if d.is_dir()),
            default=0
        )
        matrix_mtime = MATRIX_FILE.stat().st_mtime
        
        if skills_mtime <= matrix_mtime:
            # skills 目录没有变化，直接返回缓存
            with open(MATRIX_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    # 需要重新计算
    print("🔄 计算四信号相关性矩阵...")
    
    # 构建图
    graph = build_graph(skills)
    graph_json = json.dumps(graph)
    
    # 构建相关性矩阵
    matrix = {}
    skill_ids = list(skills.keys())
    
    for i, skill_a_id in enumerate(skill_ids):
        skill_a_data = skills[skill_a_id]
        matrix[skill_a_id] = {}
        
        for skill_b_id in skill_ids:
            if skill_a_id == skill_b_id:
                continue
            
            skill_b_data = skills[skill_b_id]
            
            # 计算相关性
            score = calculate_pair_relevance(
                skill_a_id,
                skill_a_data,
                skill_b_id,
                skill_b_data,
                graph_json
            )
            
            if score > 0:
                matrix[skill_a_id][skill_b_id] = score
    
    # 保存矩阵
    MATRIX_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MATRIX_FILE, 'w', encoding='utf-8') as f:
        json.dump(matrix, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 相关性矩阵已保存: {MATRIX_FILE}")
    
    return matrix


# ============================================================================
# 便捷函数
# ============================================================================

def get_related_skills(skill_name: str, top_n: int = 5, min_score: float = 0.5) -> List[Tuple[str, float]]:
    """获取与指定技能最相关的技能"""
    # 加载矩阵
    if not MATRIX_FILE.exists():
        return []
    
    with open(MATRIX_FILE, 'r', encoding='utf-8') as f:
        matrix = json.load(f)
    
    if skill_name not in matrix:
        return []
    
    # 获取相关技能
    related = matrix[skill_name]
    sorted_related = sorted(related.items(), key=lambda x: x[1], reverse=True)
    
    # 过滤低分
    filtered = [(s, score) for s, score in sorted_related if score >= min_score]
    
    return filtered[:top_n]


# ============================================================================
# CLI 入口
# ============================================================================

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Skill Graph Relevance - 四信号相关性计算")
    parser.add_argument('--test', action='store_true', help='测试计算')
    parser.add_argument('--export', action='store_true', help='导出矩阵')
    parser.add_argument('--force', action='store_true', help='强制全量计算')
    parser.add_argument('--skill', type=str, help='获取相关技能')
    parser.add_argument('--top', type=int, default=5, help='返回前 N 个')
    
    args = parser.parse_args()
    
    if args.test:
        print("🔍 加载技能数据...")
        skills = load_skills()
        print(f"✅ 加载了 {len(skills)} 个技能")
        
        print("\n📊 计算相关性矩阵...")
        start_time = time.time()
        matrix = calculate_all_relevance_incremental(skills, force=args.force)
        elapsed = time.time() - start_time
        
        print(f"✅ 计算完成，耗时 {elapsed:.2f} 秒")
        
        # 统计
        total_pairs = sum(len(v) for v in matrix.values())
        avg_score = sum(sum(v.values()) for v in matrix.values()) / max(total_pairs, 1)
        
        print(f"\n📈 统计:")
        print(f"  技能数: {len(matrix)}")
        print(f"  相关对数: {total_pairs}")
        print(f"  平均分数: {avg_score:.4f}")
        
        # 示例
        if matrix:
            first_skill = list(matrix.keys())[0]
            print(f"\n📌 示例: {first_skill} 的相关技能:")
            for related, score in sorted(matrix[first_skill].items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"  - {related}: {score:.4f}")
    
    elif args.export:
        print("🔍 加载技能数据...")
        skills = load_skills()
        
        print("📊 计算相关性矩阵...")
        matrix = calculate_all_relevance_incremental(skills, force=args.force)
        
        print(f"✅ 矩阵已导出: {MATRIX_FILE}")
        print(f"   技能数: {len(matrix)}")
        print(f"   相关对数: {sum(len(v) for v in matrix.values())}")
    
    elif args.skill:
        related = get_related_skills(args.skill, top_n=args.top)
        
        if not related:
            print(f"❌ 未找到技能: {args.skill}")
        else:
            print(f"📊 与 {args.skill} 最相关的 {len(related)} 个技能:\n")
            for i, (skill, score) in enumerate(related, 1):
                print(f"  {i}. {skill} ({score:.4f})")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
