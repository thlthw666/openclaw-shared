#!/usr/bin/env python3
"""
LLM Wiki Gap Detection — 知识缺口检测
基于图结构发现：孤立节点、稀疏社区、桥接节点

用法：
  python3 gap-detection.py --project /path/to/llm-wiki
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path


def extract_wikilinks(content: str) -> list[str]:
    return re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', content)


def build_graph(wiki_dir: Path) -> tuple[dict, dict, set]:
    """构建图：nodes, edges, communities"""
    slug_map = {}  # slug -> (file, type)
    outlinks_map = defaultdict(set)  # slug -> set of target slugs
    
    for f in wiki_dir.rglob('*.md'):
        if f.name in ('index.md', 'log.md'):
            continue
        
        rel = f.relative_to(wiki_dir)
        slug = str(rel.with_suffix(''))
        slug_map[slug] = (f, detect_type(f, content := f.read_text(encoding='utf-8')))
        
        for link in extract_wikilinks(content):
            link_slug = link.lower()
            outlinks_map[slug].add(link_slug)
    
    # 构建边
    edges = []
    for src, targets in outlinks_map.items():
        for tgt in targets:
            if tgt in slug_map:
                edges.append((src, tgt))
    
    return slug_map, outlinks_map, edges


def detect_type(f: Path, content: str) -> str:
    """检测页面类型"""
    rel = str(f.parent.relative_to(f.parent.parent))
    if 'entities' in rel or 'entities' in str(f):
        return 'entity'
    if 'concepts' in rel or 'concepts' in str(f):
        return 'concept'
    if 'synthesis' in rel or 'synthesis' in str(f):
        return 'synthesis'
    if 'sources' in rel or 'sources' in str(f):
        return 'source'
    return 'unknown'


def louvain_community(nodes: list, edges: list) -> dict:
    """简化版 Louvain 社区发现"""
    # 建邻接表
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    
    # 初始化：每个节点独立社区
    community = {n: i for i, n in enumerate(nodes)}
    
    # 迭代合并
    improved = True
    while improved:
        improved = False
        for node in nodes:
            node_comm = community[node]
            neighbors = adj[node]
            if not neighbors:
                continue
            
            # 统计邻居社区
            comm_counts = defaultdict(int)
            for nb in neighbors:
                comm_counts[community[nb]] += 1
            
            # 找到最佳社区
            best_comm = max(comm_counts, key=comm_counts.get)
            if best_comm != node_comm:
                community[node] = best_comm
                improved = True
    
    return community


def detect_gaps(project_path: Path, limit: int = 8) -> list[dict]:
    wiki_dir = project_path / 'wiki'
    if not wiki_dir.exists():
        return []
    
    slug_map, outlinks_map, edges = build_graph(wiki_dir)
    nodes = list(slug_map.keys())
    
    if not nodes:
        return []
    
    # 计算 degree
    degree = defaultdict(int)
    for src, tgt in edges:
        degree[src] += 1
        degree[tgt] += 1
    
    gaps = []
    
    # 1. 孤立节点（degree <= 1）
    isolated = [n for n in nodes if degree[n] <= 1]
    if isolated:
        gaps.append({
            'type': 'isolated-node',
            'title': f"{len(isolated)} 个孤立页面",
            'description': ', '.join(isolated[:5]) + ('...' if len(isolated) > 5 else ''),
            'node_ids': isolated[:5],
            'suggestion': '这些页面链接少或无链接。建议添加 [[wikilink]] 或补充内容。'
        })
    
    # 2. Louvain 社区 + 稀疏社区
    try:
        community_map = louvain_community(nodes, edges)
    except Exception:
        community_map = {n: i % 3 for i, n in enumerate(nodes)}
    
    comm_nodes = defaultdict(list)
    for node, comm in community_map.items():
        comm_nodes[comm].append(node)
    
    comm_edges = defaultdict(int)
    for src, tgt in edges:
        if community_map[src] == community_map[tgt]:
            comm_edges[community_map[src]] += 1
    
    for comm_id, comm_node_list in comm_nodes.items():
        n = len(comm_node_list)
        if n >= 3:
            internal_edges = comm_edges[comm_id]
            max_edges = n * (n - 1) // 2
            cohesion = internal_edges / max_edges if max_edges > 0 else 0
            
            if cohesion < 0.15:
                gaps.append({
                    'type': 'sparse-community',
                    'title': f"稀疏社区: {comm_node_list[0]} 等{n}页",
                    'description': f"内聚性 {cohesion:.2f}，内部链接弱",
                    'node_ids': comm_node_list,
                    'suggestion': '建议在集群内页面添加交叉链接，或研究补充内容。'
                })
    
    # 3. 桥接节点（degree >= 3 的跨社区节点）
    comm_neighbors = defaultdict(set)
    for src, tgt in edges:
        comm_neighbors[src].add(community_map[tgt])
        comm_neighbors[tgt].add(community_map[src])
    
    bridges = [(n, len(comm_neighbors[n])) for n in nodes if len(comm_neighbors[n]) >= 3]
    bridges.sort(key=lambda x: x[1], reverse=True)
    
    for node, comm_count in bridges[:3]:
        f, node_type = slug_map[node]
        gaps.append({
            'type': 'bridge-node',
            'title': f"桥接节点: {node}",
            'description': f"连接 {comm_count} 个知识集群，是关键枢纽",
            'node_ids': [node],
            'suggestion': '确保该页面内容完整，它是整个 wiki 的关键连接点。'
        })
    
    return gaps[:limit]


def main():
    parser = argparse.ArgumentParser(description='LLM Wiki Gap Detection')
    parser.add_argument('--project', required=True, help='LLM Wiki 项目目录')
    parser.add_argument('--limit', type=int, default=8, help='最大输出数量')
    
    args = parser.parse_args()
    project = Path(args.project)
    
    print("[gap-detection] 开始分析知识缺口...")
    gaps = detect_gaps(project, args.limit)
    
    if not gaps:
        print("[gap-detection] ✅ 未发现明显知识缺口")
        return
    
    print(f"\n{'='*60}")
    print(f"知识缺口报告 — {len(gaps)} 个发现")
    print(f"{'='*60}")
    
    for g in gaps:
        icon = {'isolated-node': '🔵', 'sparse-community': '🟡', 'bridge-node': '🟢'}.get(g['type'], '📌')
        print(f"\n{icon} [{g['type']}] {g['title']}")
        print(f"   {g['description']}")
        print(f"   💡 {g['suggestion']}")
    
    print(f"\n{'='*60}")


if __name__ == '__main__':
    main()
