#!/usr/bin/env python3
"""
Enhanced Skill Router - 增强技能路由器

功能:
1. 精确匹配:技能名完全匹配
2. 模糊匹配:技能名部分匹配(支持拼音、缩写)
3. 语义匹配:基于技能描述的语义相似度
4. 能力索引:基于 Capability Index 的能力查询

使用方式:
    python3 enhanced_skill_router.py --query "创建飞书任务" --mode semantic
    python3 enhanced_skill_router.py --query "feishu-task" --mode exact
    python3 enhanced_skill_router.py --query "task" --mode fuzzy
"""

import json
import os
import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import re

# 添加共享 Python 路径
sys.path.insert(0, '/root/.openclaw/shared-python')

class EnhancedSkillRouter:
    def __init__(self):
        self.openclaw_root = Path.home() / '.openclaw'
        self.capability_index_path = self.openclaw_root / 'shared-memory' / 'capability-index.json'
        self.capability_index = self._load_capability_index()

    def _load_capability_index(self) -> Dict:
        """加载能力索引"""
        if not self.capability_index_path.exists():
            return {"agents": []}

        with open(self.capability_index_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _load_skill_metadata(self, skill_path: Path) -> Optional[Dict]:
        """加载技能元数据(从 SKILL.md 的 YAML frontmatter)"""
        skill_md = skill_path / 'SKILL.md'
        if not skill_md.exists():
            return None

        try:
            with open(skill_md, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取 YAML frontmatter
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    # 简单解析(不依赖 PyYAML)
                    metadata = {}
                    for line in yaml_content.strip().split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            metadata[key.strip()] = value.strip()
                    return metadata
        except Exception as e:
            print(f"Warning: Failed to load metadata for {skill_path}: {e}", file=sys.stderr)

        return None

    def exact_match(self, query: str) -> List[Dict]:
        """精确匹配:技能名完全匹配"""
        results = []
        
        for agent_id, agent in self.capability_index.get('agents', {}).items():
            # 检查 workspace_skills
            for skill in agent.get('workspace_skills', []):
                if skill.lower() == query.lower():
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': f"/root/.openclaw/workspace-{agent_id}",
                        'match_type': 'exact',
                        'score': 1.0
                    })
            
            # 检查 shared_skills
            for skill in agent.get('shared_skills', []):
                if skill.lower() == query.lower():
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': '/root/.openclaw/skills',
                        'match_type': 'exact',
                        'score': 1.0
                    })
            
            # 检查 extension_skills
            for skill in agent.get('extension_skills', []):
                if skill.lower() == query.lower():
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': '/root/.openclaw/extensions/openclaw-lark/skills',
                        'match_type': 'exact',
                        'score': 1.0
                    })
        
        return results

    def fuzzy_match(self, query: str, threshold: float = 0.6) -> List[Dict]:
        """模糊匹配:技能名部分匹配"""
        results = []
        query_lower = query.lower()
        
        for agent_id, agent in self.capability_index.get('agents', {}).items():
            # 检查 workspace_skills
            for skill in agent.get('workspace_skills', []):
                skill_lower = skill.lower()
                
                # 计算相似度(简单的子串匹配)
                if query_lower in skill_lower:
                    score = len(query_lower) / len(skill_lower)
                elif skill_lower in query_lower:
                    score = len(skill_lower) / len(query_lower)
                else:
                    # Levenshtein 距离(简化版)
                    score = self._simple_similarity(query_lower, skill_lower)
                
                if score >= threshold:
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': f"/root/.openclaw/workspace-{agent_id}",
                        'match_type': 'fuzzy',
                        'score': score
                    })
            
            # 检查 shared_skills
            for skill in agent.get('shared_skills', []):
                skill_lower = skill.lower()
                
                if query_lower in skill_lower:
                    score = len(query_lower) / len(skill_lower)
                elif skill_lower in query_lower:
                    score = len(skill_lower) / len(query_lower)
                else:
                    score = self._simple_similarity(query_lower, skill_lower)
                
                if score >= threshold:
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': '/root/.openclaw/skills',
                        'match_type': 'fuzzy',
                        'score': score
                    })
            
            # 检查 extension_skills
            for skill in agent.get('extension_skills', []):
                skill_lower = skill.lower()
                
                if query_lower in skill_lower:
                    score = len(query_lower) / len(skill_lower)
                elif skill_lower in query_lower:
                    score = len(skill_lower) / len(query_lower)
                else:
                    score = self._simple_similarity(query_lower, skill_lower)
                
                if score >= threshold:
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': '/root/.openclaw/extensions/openclaw-lark/skills',
                        'match_type': 'fuzzy',
                        'score': score
                    })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def semantic_match(self, query: str, threshold: float = 0.5) -> List[Dict]:
        """语义匹配:基于技能描述的语义相似度"""
        results = []
        query_lower = query.lower()
        query_keywords = set(re.findall(r'\w+', query_lower))

        for agent_id, agent in self.capability_index.get('agents', {}).items():
            all_skills = agent.get('workspace_skills', []) + agent.get('shared_skills', [])

            for skill in all_skills:
                # 加载技能元数据
                skill_path = Path(f"/root/.openclaw/workspace-{agent_id}") / 'skills' / skill
                if not skill_path.exists():
                    skill_path = self.openclaw_root / 'skills' / skill
                    if not skill_path.exists():
                        skill_path = self.openclaw_root / 'extensions' / 'openclaw-lark' / 'skills' / skill

                if not skill_path.exists():
                    continue

                metadata = self._load_skill_metadata(skill_path)
                if not metadata or 'description' not in metadata:
                    continue

                description = metadata['description'].lower()
                description_keywords = set(re.findall(r'\w+', description))

                # 计算关键词重叠度
                overlap = len(query_keywords & description_keywords)
                score = overlap / max(len(query_keywords), 1)

                if score >= threshold:
                    results.append({
                        'skill': skill,
                        'agent': agent_id,
                        'workspace': str(skill_path.parent.parent),
                        'description': metadata['description'][:100] + '...',
                        'match_type': 'semantic',
                        'score': score
                    })

        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def capability_match(self, query: str) -> List[Dict]:
        """能力匹配:基于 Capability Index 的能力查询"""
        results = []
        query_lower = query.lower()

        for agent_id, agent in self.capability_index.get('agents', {}).items():
            # 检查工具列表
            for tool in agent.get('tools', []):
                if query_lower in tool.lower():
                    results.append({
                        'type': 'tool',
                        'name': tool,
                        'agent': agent_id,
                        'workspace': f"/root/.openclaw/workspace-{agent_id}",
                        'match_type': 'capability',
                        'score': 0.9
                    })

            # 检查描述
            description = agent.get('description', '').lower()
            if query_lower in description:
                results.append({
                    'type': 'agent',
                    'name': agent_id,
                    'description': agent['description'],
                    'workspace': f"/root/.openclaw/workspace-{agent_id}",
                    'match_type': 'capability',
                    'score': 0.8
                })

        return results

    def _simple_similarity(self, s1: str, s2: str) -> float:
        """简单的字符串相似度计算(基于最长公共子序列)"""
        if not s1 or not s2:
            return 0.0

        # 最长公共子序列长度
        m, n = len(s1), len(s2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if s1[i-1] == s2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])

        lcs_length = dp[m][n]
        return lcs_length / max(m, n)

    def route(self, query: str, mode: str = 'auto', limit: int = 5) -> List[Dict]:
        """
        路由查询到最匹配的技能

        Args:
            query: 查询字符串
            mode: 匹配模式(exact/fuzzy/semantic/capability/auto)
            limit: 返回结果数量限制

        Returns:
            匹配结果列表
        """
        if mode == 'exact':
            results = self.exact_match(query)
        elif mode == 'fuzzy':
            results = self.fuzzy_match(query)
        elif mode == 'semantic':
            results = self.semantic_match(query)
        elif mode == 'capability':
            results = self.capability_match(query)
        elif mode == 'auto':
            # 自动模式:依次尝试精确 → 模糊 → 语义
            results = self.exact_match(query)
            if not results:
                results = self.fuzzy_match(query)
            if not results:
                results = self.semantic_match(query)
        else:
            raise ValueError(f"Unknown mode: {mode}")

        return results[:limit]


def main():
    import argparse

    parser = argparse.ArgumentParser(description='Enhanced Skill Router')
    parser.add_argument('--query', required=True, help='查询字符串')
    parser.add_argument('--mode', default='auto',
                       choices=['exact', 'fuzzy', 'semantic', 'capability', 'auto'],
                       help='匹配模式')
    parser.add_argument('--limit', type=int, default=5, help='返回结果数量限制')
    parser.add_argument('--json', action='store_true', help='输出 JSON 格式')

    args = parser.parse_args()

    router = EnhancedSkillRouter()
    results = router.route(args.query, mode=args.mode, limit=args.limit)

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        if not results:
            print(f"No skills found for query: {args.query}")
            return

        print(f"Found {len(results)} skill(s) for query: {args.query}\n")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result.get('skill', result.get('name', 'N/A'))}")
            print(f"   Agent: {result['agent']}")
            print(f"   Match Type: {result['match_type']}")
            print(f"   Score: {result['score']:.2f}")
            if 'description' in result:
                print(f"   Description: {result['description']}")
            print()


if __name__ == '__main__':
    main()
