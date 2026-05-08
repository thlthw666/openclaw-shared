#!/usr/bin/env python3
"""
Skill Search Tool - 基于 MoliBot SkillSearch 机制

核心机制：
1. Local Search：本地关键词 + 别名匹配
2. API Search：AI 语义匹配（可选）

两层搜索策略：
- Local 优先：快速、便宜
- API 补充：语义理解、模糊匹配
- isClearLocalWinner：本地结果明确时跳过 API

使用方式：
    python3 skill_search.py "帮我搜索天气" --max-results 3
    python3 skill_search.py "创建飞书任务" --mode local
    python3 skill_search.py "处理微信文章" --mode api
"""

import json
import os
import sys
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict

# 添加共享 Python 路径
sys.path.insert(0, '/root/.openclaw/shared-python')


@dataclass
class SkillMatch:
    """技能匹配结果"""
    name: str
    file_path: str
    scope: str  # workspace / shared / extension
    score: int  # 0-100
    reasons: List[str]
    
    def to_dict(self) -> Dict:
        return asdict(self)


class SkillSearchTool:
    def __init__(self):
        self.openclaw_root = Path.home() / '.openclaw'
        self.capability_index_path = self.openclaw_root / 'shared-memory' / 'capability-index.json'
        self.capability_index = self._load_capability_index()
        
        # 配置
        self.config = {
            'local_enabled': True,
            'api_enabled': True,
            'min_confidence': 0.4,  # MoliBot: 0.4
            'local_threshold': 40,  # MoliBot: 40
            'clear_winner_margin': 15,  # MoliBot: 15 分差
            'api_timeout_ms': 10000,
        }
    
    def _load_capability_index(self) -> Dict:
        """加载能力索引"""
        if not self.capability_index_path.exists():
            return {"agents": {}}
        
        with open(self.capability_index_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _tokenize(self, text: str) -> set:
        """中英文分词"""
        import re
        # 英文按单词分割，中文按字符（保留2-4字词组）
        tokens = set()
        # 英文词
        english = re.findall(r'[a-zA-Z0-9_]+', text)
        tokens.update(w.lower() for w in english)
        # 中文：提取2-4个连续汉字
        chinese = re.findall(r'[\u4e00-\u9fff]{2,4}', text)
        tokens.update(c.lower() for c in chinese)
        # 单字
        chars = re.findall(r'[\u4e00-\u9fff]', text)
        tokens.update(c.lower() for c in chars)
        return tokens
    
    def _load_skill_metadata(self, skill_path: Path) -> Optional[Dict]:
        """加载技能元数据"""
        skill_md = skill_path / 'SKILL.md'
        if not skill_md.exists():
            return None
        
        try:
            with open(skill_md, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    metadata = {}
                    
                    # 简单解析：处理 description 多行情况
                    lines = yaml_content.strip().split('\n')
                    i = 0
                    while i < len(lines):
                        line = lines[i]
                        if ':' in line:
                            key, value = line.split(':', 1)
                            key = key.strip()
                            value = value.strip()
                            
                            # 处理多行 description
                            if key == 'description' and value == '|':
                                # 收集后续行直到遇到新字段
                                desc_lines = []
                                i += 1
                                while i < len(lines):
                                    next_line = lines[i]
                                    # 新字段开始（没有缩进或以 - 开头的是列表项）
                                    if next_line.strip() and not next_line.startswith(' ') and not next_line.startswith('- '):
                                        break
                                    if next_line.strip() and not next_line.startswith('  '):
                                        break
                                    desc_lines.append(next_line.strip())
                                    i += 1
                                metadata[key] = ' '.join(desc_lines)[:200]
                                continue
                            else:
                                metadata[key] = value
                        i += 1
                    
                    return metadata
        except Exception as e:
            print(f"Warning: Failed to load metadata for {skill_path}: {e}", file=sys.stderr)
        
        return None
    
    def load_skills(self) -> List[Dict]:
        """从 Capability Index 加载所有技能（去重）"""
        skills = []
        seen = set()  # 去重
        
        for agent_id, agent in self.capability_index.get('agents', {}).items():
            # Workspace skills
            for skill_name in agent.get('workspace_skills', []):
                key = ('workspace', skill_name)
                if key not in seen:
                    seen.add(key)
                    skills.append({
                        'name': skill_name,
                        'scope': 'workspace',
                        'workspace': f'/root/.openclaw/workspace-{agent_id}',
                        'path': f'/root/.openclaw/workspace-{agent_id}/skills/{skill_name}'
                    })
            
            # Shared skills
            for skill_name in agent.get('shared_skills', []):
                key = ('shared', skill_name)
                if key not in seen:
                    seen.add(key)
                    skills.append({
                        'name': skill_name,
                        'scope': 'shared',
                        'workspace': f'/root/.openclaw/workspace-{agent_id}',
                        'path': f'/root/.openclaw/skills/{skill_name}'
                    })
            
            # Extension skills（只加载一次）
            if agent_id == 'general-agent':
                for skill_name in agent.get('extension_skills', []):
                    key = ('extension', skill_name)
                    if key not in seen:
                        seen.add(key)
                        skills.append({
                            'name': skill_name,
                            'scope': 'extension',
                            'workspace': f'/root/.openclaw/workspace-{agent_id}',
                            'path': f'/root/.openclaw/extensions/openclaw-lark/skills/{skill_name}'
                        })
        
        return skills
    
    def search_locally(self, skills: List[Dict], intent: str, max_results: int = 5) -> List[SkillMatch]:
        """
        本地搜索：关键词 + 别名匹配
        
        匹配逻辑：
        1. 技能名完全匹配：100分
        2. 技能名包含意图：80分
        3. 意图包含技能名：60分
        4. description 关键词匹配：40分
        """
        if not intent.strip():
            return []
        
        intent_lower = intent.lower()
        intent_keywords = self._tokenize(intent_lower)
        matches = []
        
        for skill in skills:
            skill_name = skill['name']
            skill_name_lower = skill_name.lower()
            score = 0
            reasons = []
            
            # 1. 完全匹配
            if skill_name_lower == intent_lower:
                score = 100
                reasons.append('exact_name_match')
            
            # 2. 技能名包含意图
            elif skill_name_lower in intent_lower:
                score = 80
                reasons.append('skill_name_in_intent')
            
            # 3. 意图包含技能名
            elif intent_lower in skill_name_lower:
                score = 60
                reasons.append('intent_in_skill_name')
            
            # 4. 加载 description 进行关键词匹配
            else:
                skill_path = Path(skill['path'])
                metadata = self._load_skill_metadata(skill_path)
                
                if metadata and 'description' in metadata:
                    desc_lower = metadata['description'].lower()
                    desc_keywords = self._tokenize(desc_lower)
                    
                    # 计算关键词重叠
                    overlap = len(intent_keywords & desc_keywords)
                    if overlap > 0:
                        score = min(40, overlap * 10)  # 最多40分
                        reasons.append(f'description_keyword_match({overlap})')
                
                # 检查别名（如果有）
                if 'aliases' in skill:
                    for alias in skill['aliases']:
                        if alias.lower() in intent_lower:
                            score = max(score, 70)
                            reasons.append('alias_match')
                            break
            
            if score > 0:
                matches.append(SkillMatch(
                    name=skill_name,
                    file_path=skill['path'],
                    scope=skill['scope'],
                    score=score,
                    reasons=reasons
                ))
        
        # 按分数排序，取前 max_results
        matches.sort(key=lambda x: x.score, reverse=True)
        return matches[:max_results]
    
    def is_clear_local_winner(self, matches: List[SkillMatch]) -> bool:
        """
        判断本地结果是否是明确的赢家
        
        MoliBot 逻辑：
        - 0 个结果：False
        - 1 个结果：>= 40 分 → True
        - 多个结果：>= 40 分 且 比第二名高 15 分以上 → True
        """
        if len(matches) == 0:
            return False
        
        if len(matches) == 1:
            return matches[0].score >= self.config['local_threshold']
        
        return (
            matches[0].score >= self.config['local_threshold'] and
            matches[0].score - matches[1].score >= self.config['clear_winner_margin']
        )
    
    def search_via_api(self, intent: str, skills: List[Dict], max_results: int = 5) -> Tuple[List[SkillMatch], List[str]]:
        """
        API 搜索：AI 语义匹配
        
        返回：(匹配结果, 诊断信息)
        """
        diagnostics = []
        
        # 检查 API 配置
        # 这里可以接入 OpenAI / Claude 等 API
        # 为了保持简单，暂时返回空结果
        # 实际实现时可以参考 MoliBot 的 API 调用逻辑
        
        return [], diagnostics
    
    def search(self, intent: str, max_results: int = 5, mode: str = 'auto') -> Dict:
        """
        主搜索入口
        
        Args:
            intent: 用户意图
            max_results: 最大返回结果数
            mode: 搜索模式
                - 'auto': 自动（两层结合）
                - 'local': 只用本地搜索
                - 'api': 只用 API 搜索
        
        Returns:
            搜索结果字典
        """
        diagnostics = []
        source = 'none'
        matches = []
        
        # 1. 加载技能列表
        skills = self.load_skills()
        
        if mode == 'api':
            # 只用 API
            matches, diagnostics = self.search_via_api(intent, skills, max_results)
            source = 'api' if matches else 'none'
        else:
            # Local 优先
            if self.config['local_enabled']:
                matches = self.search_locally(skills, intent, max_results)
                source = 'local' if matches else 'none'
                
                # 判断是否需要 API 补充
                if (mode == 'auto' and 
                    self.config['api_enabled'] and 
                    len(matches) > 0 and 
                    not self.is_clear_local_winner(matches)):
                    
                    api_matches, api_diagnostics = self.search_via_api(intent, skills, max_results)
                    diagnostics.extend(api_diagnostics)
                    
                    if api_matches:
                        # 合并结果
                        all_matches = {m.name: m for m in matches}
                        for m in api_matches:
                            if m.name not in all_matches:
                                all_matches[m.name] = m
                        
                        matches = sorted(all_matches.values(), key=lambda x: x.score, reverse=True)[:max_results]
                        source = 'local+api'
            
            # 如果本地没结果，尝试 API
            if not matches and self.config['api_enabled']:
                matches, diagnostics = self.search_via_api(intent, skills, max_results)
                source = 'api' if matches else 'none'
        
        # 构建输出
        if not matches:
            suffix = f"\nDiagnostics:\n- " + "\n- ".join(diagnostics) if diagnostics else ""
            return {
                'content': f"No matching skill found for: {intent}{suffix}",
                'details': {
                    'matches': [],
                    'source': source,
                    'diagnostics': diagnostics
                }
            }
        
        lines = []
        for i, match in enumerate(matches, 1):
            reasons = ', '.join(match.reasons) if match.reasons else 'none'
            lines.append(
                f"{i}. {match.name}\n"
                f"   skill_file: {match.file_path}\n"
                f"   scope: {match.scope}\n"
                f"   score: {match.score}\n"
                f"   reasons: {reasons}"
            )
        
        if diagnostics:
            lines.append("\nDiagnostics:")
            for d in diagnostics:
                lines.append(f"- {d}")
        
        return {
            'content': '\n'.join(lines),
            'details': {
                'matches': [m.to_dict() for m in matches],
                'source': source,
                'diagnostics': diagnostics
            }
        }


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Skill Search Tool - 基于 MoliBot 机制')
    parser.add_argument('intent', help='搜索意图')
    parser.add_argument('--max-results', type=int, default=5, help='最大结果数')
    parser.add_argument('--mode', default='auto', 
                       choices=['auto', 'local', 'api'],
                       help='搜索模式')
    parser.add_argument('--json', action='store_true', help='输出 JSON 格式')
    
    args = parser.parse_args()
    
    search_tool = SkillSearchTool()
    result = search_tool.search(args.intent, max_results=args.max_results, mode=args.mode)
    
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(result['content'])


if __name__ == '__main__':
    main()
