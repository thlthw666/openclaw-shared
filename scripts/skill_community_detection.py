#!/usr/bin/env python3
"""
Louvain 社区检测

基于 LLM Wiki 的核心算法：
- 使用 Louvain 算法检测技能社区
- 计算社区凝聚度（cohesion）
- 识别技能簇（clusters）

源代码: https://github.com/nashsu/llm_wiki/blob/main/src/lib/wiki-graph.ts

依赖:
pip install networkx python-louvain
"""

import json
import networkx as nx
from pathlib import Path
from typing import Dict, List, Tuple, Set
from collections import defaultdict

try:
    import community as community_louvain
except ImportError:
    print("❌ 缺少依赖: pip install python-louvain")
    exit(1)

# 配置
RELEVANCE_MATRIX_FILE = Path.home() / ".openclaw" / "shared-memory" / "skill-relevance-matrix.json"
SKILLS_DIR = Path.home() / ".openclaw" / "skills"

def load_relevance_matrix() -> Dict[str, Dict[str, float]]:
    """加载相关性矩阵"""
    if not RELEVANCE_MATRIX_FILE.exists():
        raise FileNotFoundError(f"Relevance matrix not found: {RELEVANCE_MATRIX_FILE}")
    
    with open(RELEVANCE_MATRIX_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def build_graph(relevance_matrix: Dict[str, Dict[str, float]], 
                min_weight: float = 0.5) -> nx.Graph:
    """构建技能图谱"""
    G = nx.Graph()
    
    # 添加节点
    for skill_id in relevance_matrix.keys():
        G.add_node(skill_id)
    
    # 添加边（只保留权重 >= min_weight 的边）
    for skill_a, related in relevance_matrix.items():
        for skill_b, weight in related.items():
            if weight >= min_weight and skill_a < skill_b:  # 避免重复
                G.add_edge(skill_a, skill_b, weight=weight)
    
    return G

def detect_communities(G: nx.Graph, resolution: float = 1.0) -> Dict[str, int]:
    """
    Louvain 社区检测
    
    参数:
    - resolution: 分辨率参数（越大社区越多越小）
    
    返回:
    - {skill_id: community_id}
    """
    partition = community_louvain.best_partition(G, resolution=resolution)
    return partition

def calculate_cohesion(G: nx.Graph, community: Set[str]) -> float:
    """
    计算社区凝聚度（与 LLM Wiki 完全一致）
    
    公式: cohesion = intra_edges / possible_edges
    
    - intra_edges: 社区内部边数
    - possible_edges: 社区内可能的最大边数 = n * (n - 1) / 2
    """
    n = len(community)
    
    if n <= 1:
        return 0.0
    
    # 计算社区内部边数
    intra_edges = 0
    for node_a in community:
        for node_b in community:
            if node_a < node_b and G.has_edge(node_a, node_b):
                intra_edges += 1
    
    # 计算可能的最大边数
    possible_edges = n * (n - 1) / 2
    
    # 计算凝聚度
    cohesion = intra_edges / possible_edges if possible_edges > 0 else 0.0
    
    return cohesion

def analyze_communities(G: nx.Graph, partition: Dict[str, int]) -> List[Dict]:
    """分析社区"""
    # 按社区分组
    communities = defaultdict(set)
    for skill_id, community_id in partition.items():
        communities[community_id].add(skill_id)
    
    # 分析每个社区
    results = []
    
    for community_id, members in communities.items():
        # 计算凝聚度
        cohesion = calculate_cohesion(G, members)
        
        # 计算社区内部边权重总和
        total_weight = 0.0
        edge_count = 0
        
        for node_a in members:
            for node_b in members:
                if node_a < node_b and G.has_edge(node_a, node_b):
                    total_weight += G[node_a][node_b]['weight']
                    edge_count += 1
        
        avg_weight = total_weight / edge_count if edge_count > 0 else 0.0
        
        results.append({
            "community_id": community_id,
            "size": len(members),
            "members": sorted(list(members)),
            "cohesion": cohesion,
            "edge_count": edge_count,
            "avg_weight": avg_weight
        })
    
    # 按凝聚度降序排序
    results.sort(key=lambda x: x['cohesion'], reverse=True)
    
    return results

def get_skill_category(skill_name: str) -> str:
    """获取技能类型"""
    evolution_file = SKILLS_DIR / skill_name / "evolution.json"
    
    if not evolution_file.exists():
        return "unknown"
    
    with open(evolution_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get("category", "unknown")

def export_communities(communities: List[Dict], output_file: Path):
    """导出社区检测结果"""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(communities, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Louvain 社区检测")
    parser.add_argument("--min-weight", type=float, default=0.5, help="最小边权重")
    parser.add_argument("--resolution", type=float, default=1.0, help="分辨率参数")
    parser.add_argument("--export", help="导出结果到文件")
    parser.add_argument("--top", type=int, default=10, help="显示前 N 个社区")
    
    args = parser.parse_args()
    
    print("🔍 加载相关性矩阵...")
    relevance_matrix = load_relevance_matrix()
    print(f"✅ 加载了 {len(relevance_matrix)} 个技能")
    
    print("\n🔨 构建技能图谱...")
    G = build_graph(relevance_matrix, min_weight=args.min_weight)
    print(f"✅ 节点: {G.number_of_nodes()}, 边: {G.number_of_edges()}")
    
    print(f"\n🔬 Louvain 社区检测 (resolution={args.resolution})...")
    partition = detect_communities(G, resolution=args.resolution)
    
    print("\n📊 分析社区...")
    communities = analyze_communities(G, partition)
    
    print(f"\n✅ 检测到 {len(communities)} 个社区\n")
    
    # 显示 Top N 社区
    print(f"**Top {args.top} 社区（按凝聚度排序）**:\n")
    
    for i, community in enumerate(communities[:args.top], 1):
        print(f"{i}. 社区 {community['community_id']}")
        print(f"   大小: {community['size']} 个技能")
        print(f"   凝聚度: {community['cohesion']:.4f}")
        print(f"   平均权重: {community['avg_weight']:.4f}")
        print(f"   边数: {community['edge_count']}")
        
        # 显示成员（最多 5 个）
        members = community['members'][:5]
        print(f"   成员: {', '.join(members)}")
        if len(community['members']) > 5:
            print(f"         ... 还有 {len(community['members']) - 5} 个")
        
        # 显示类型分布
        categories = defaultdict(int)
        for member in community['members']:
            category = get_skill_category(member)
            categories[category] += 1
        
        print(f"   类型: {dict(categories)}")
        print()
    
    # 导出结果
    if args.export:
        export_path = Path(args.export)
        export_communities(communities, export_path)
        print(f"✅ 结果已导出: {export_path}")
