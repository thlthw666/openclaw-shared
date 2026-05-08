#!/usr/bin/env python3
"""
Skill Graph Relevance - 四信号知识图谱相关性计算

基于 LLM Wiki 的核心算法：
- 信号1: 显式引用（×3.0）
- 信号2: 来源重叠（×4.0）- 最高权重
- 信号3: Adamic-Adar 共同邻居（×1.5）
- 信号4: 类型亲和（×1.0）

源代码: https://github.com/nashsu/llm_wiki/blob/main/src/lib/graph-relevance.ts
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Set, Tuple

# 权重配置（与 LLM Wiki 完全一致）
WEIGHTS = {
    "directLink": 3.0,
    "sourceOverlap": 4.0,
    "commonNeighbor": 1.5,
    "typeAffinity": 1.0,
}

# 类型亲和矩阵（与 LLM Wiki 完全一致）
TYPE_AFFINITY = {
    "browser-automation": {"browser-automation": 0.8, "data-analysis": 1.0, "document-generation": 1.2},
    "data-analysis": {"browser-automation": 1.0, "data-analysis": 0.8, "document-generation": 1.0},
    "document-generation": {"browser-automation": 1.2, "data-analysis": 1.0, "document-generation": 0.8},
    "api-integration": {"browser-automation": 1.0, "data-analysis": 1.2, "document-generation": 1.0},
    "workflow-automation": {"browser-automation": 1.2, "data-analysis": 1.0, "document-generation": 1.2},
}

class SkillNode:
    """技能节点"""
    def __init__(self, skill_id: str, data: Dict):
        self.id = skill_id
        self.name = data.get("name", skill_id)
        self.category = data.get("category", "other")
        self.sources = set(data.get("source_articles", []))
        self.dependencies = set(data.get("dependencies", []))
        self.dependents = set()  # 反向依赖（谁依赖我）
        self.co_usage = data.get("co_usage", {})
    
    def get_neighbors(self) -> Set[str]:
        """获取所有邻居（依赖 + 被依赖）"""
        return self.dependencies | self.dependents
    
    def get_degree(self) -> int:
        """获取节点度数"""
        return len(self.dependencies) + len(self.dependents)

class SkillGraph:
    """技能图谱"""
    def __init__(self):
        self.nodes: Dict[str, SkillNode] = {}
    
    def add_node(self, skill_id: str, data: Dict):
        """添加节点"""
        self.nodes[skill_id] = SkillNode(skill_id, data)
    
    def build_reverse_dependencies(self):
        """构建反向依赖"""
        for node in self.nodes.values():
            for dep_id in node.dependencies:
                if dep_id in self.nodes:
                    self.nodes[dep_id].dependents.add(node.id)
    
    def calculate_relevance(self, skill_a_id: str, skill_b_id: str) -> float:
        """计算两个技能的相关性（四信号）"""
        if skill_a_id == skill_b_id:
            return 0.0
        
        if skill_a_id not in self.nodes or skill_b_id not in self.nodes:
            return 0.0
        
        node_a = self.nodes[skill_a_id]
        node_b = self.nodes[skill_b_id]
        
        # 信号1: 显式引用（双向依赖）
        forward_links = 1 if skill_b_id in node_a.dependencies else 0
        backward_links = 1 if skill_a_id in node_b.dependencies else 0
        direct_link_score = (forward_links + backward_links) * WEIGHTS["directLink"]
        
        # 信号2: 来源重叠（同一文档衍生）
        shared_sources = node_a.sources & node_b.sources
        source_overlap_score = len(shared_sources) * WEIGHTS["sourceOverlap"]
        
        # 信号3: Adamic-Adar（共同邻居权重）
        neighbors_a = node_a.get_neighbors()
        neighbors_b = node_b.get_neighbors()
        common_neighbors = neighbors_a & neighbors_b
        
        adamic_adar = 0.0
        for neighbor_id in common_neighbors:
            if neighbor_id in self.nodes:
                neighbor = self.nodes[neighbor_id]
                degree = neighbor.get_degree()
                adamic_adar += 1.0 / math.log(max(degree, 2))
        
        common_neighbor_score = adamic_adar * WEIGHTS["commonNeighbor"]
        
        # 信号4: 类型亲和（同类型页面）
        type_a = node_a.category
        type_b = node_b.category
        
        # 如果类型不在亲和矩阵中，使用默认值 0.5
        if type_a in TYPE_AFFINITY and type_b in TYPE_AFFINITY[type_a]:
            type_affinity_value = TYPE_AFFINITY[type_a][type_b]
        else:
            type_affinity_value = 0.5
        
        type_affinity_score = type_affinity_value * WEIGHTS["typeAffinity"]
        
        # 总分
        total_score = (
            direct_link_score +
            source_overlap_score +
            common_neighbor_score +
            type_affinity_score
        )
        
        return total_score
    
    def get_related_skills(self, skill_id: str, limit: int = 5) -> List[Tuple[str, float]]:
        """获取相关技能（按相关性排序）"""
        if skill_id not in self.nodes:
            return []
        
        scored = []
        for other_id in self.nodes:
            if other_id == skill_id:
                continue
            
            relevance = self.calculate_relevance(skill_id, other_id)
            if relevance > 0:
                scored.append((other_id, relevance))
        
        # 按相关性降序排序
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored[:limit]

def load_skill_graph() -> SkillGraph:
    """加载技能图谱"""
    skills_dir = Path.home() / ".openclaw" / "skills"
    graph = SkillGraph()
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        
        evolution_file = skill_dir / "evolution.json"
        if not evolution_file.exists():
            continue
        
        try:
            with open(evolution_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            skill_id = skill_dir.name
            graph.add_node(skill_id, data)
        except Exception as e:
            print(f"⚠️ 加载 {skill_dir.name} 失败: {e}")
    
    # 构建反向依赖
    graph.build_reverse_dependencies()
    
    return graph

def test_relevance():
    """测试相关性计算"""
    print("🔍 测试四信号知识图谱相关性计算...\n")
    
    # 加载图谱
    graph = load_skill_graph()
    print(f"✅ 加载了 {len(graph.nodes)} 个技能\n")
    
    # 测试几个技能的相关性
    test_skills = list(graph.nodes.keys())[:5]
    
    for skill_id in test_skills:
        print(f"📊 {skill_id} 的相关技能:")
        related = graph.get_related_skills(skill_id, limit=5)
        
        if not related:
            print("  （无相关技能）\n")
            continue
        
        for related_id, score in related:
            print(f"  - {related_id}: {score:.2f}")
        print()

def export_relevance_matrix(output_file: str = None):
    """导出相关性矩阵"""
    if output_file is None:
        output_file = str(Path.home() / ".openclaw" / "shared-memory" / "skill-relevance-matrix.json")
    
    print("📊 导出相关性矩阵...")
    
    graph = load_skill_graph()
    
    matrix = {}
    for skill_id in graph.nodes:
        related = graph.get_related_skills(skill_id, limit=10)
        matrix[skill_id] = {
            related_id: score
            for related_id, score in related
        }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(matrix, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 相关性矩阵已导出: {output_file}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Skill Graph Relevance - 四信号知识图谱")
    parser.add_argument("--test", action="store_true", help="测试相关性计算")
    parser.add_argument("--export", action="store_true", help="导出相关性矩阵")
    parser.add_argument("--output", type=str, help="输出文件路径")
    
    args = parser.parse_args()
    
    if args.test:
        test_relevance()
    elif args.export:
        export_relevance_matrix(args.output)
    else:
        parser.print_help()
