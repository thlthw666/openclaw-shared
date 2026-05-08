#!/usr/bin/env python3
"""
Keyword Filter - 关键词过滤器

支持复杂的语法规则：
- 普通关键词: 正常匹配
- 必须包含关键词: +关键词 (必须包含)
- 排除关键词: !关键词 (不能包含)
- 组合逻辑: 支持多个关键词的AND/OR逻辑

示例:
- "人工智能 科技" # 包含任意一个关键词 (OR逻辑)
- "+人工智能 +科技" # 必须同时包含两个关键词 (AND逻辑)
- "人工智能 -广告" # 包含人工智能但不包含广告
"""

import re
from typing import List, Set, Dict, Tuple, Optional, Pattern
from dataclasses import dataclass
from loguru import logger

from ..models.trend_item import TrendItem


@dataclass
class KeywordRule:
    """关键词规则"""
    rule_type: str  # 'normal', 'required', 'exclude'
    keywords: List[str]
    pattern: Optional[re.Pattern] = None
    weight: float = 1.0
    
    def __post_init__(self):
        """初始化后处理"""
        if self.pattern is None and self.keywords:
            # 创建正则表达式模式
            escaped_keywords = [re.escape(kw) for kw in self.keywords]
            if self.rule_type in ['normal', 'required']:
                # OR逻辑: 匹配任意一个关键词
                pattern_str = '|'.join(escaped_keywords)
            else:
                # 排除逻辑: 匹配任意一个关键词但用于排除
                pattern_str = '|'.join(escaped_keywords)
            
            self.pattern = re.compile(pattern_str, re.IGNORECASE | re.UNICODE)


class KeywordFilter:
    """关键词过滤器"""
    
    def __init__(self, keyword_patterns: List[str]):
        """
        初始化关键词过滤器
        
        Args:
            keyword_patterns: 关键词模式列表
        """
        self.rules: List[KeywordRule] = []
        self._parse_keyword_patterns(keyword_patterns)
        
        # 预编译常用正则表达式
        self.url_pattern = re.compile(r'https?://[^\s]+')
        self.html_pattern = re.compile(r'<[^>]+>')
        
        logger.info(f"KeywordFilter initialized with {len(self.rules)} rules")
    
    def _parse_keyword_patterns(self, patterns: List[str]):
        """
        解析关键词模式
        
        Args:
            patterns: 关键词模式列表
        """
        for pattern in patterns:
            if not pattern or not pattern.strip():
                continue
            
            pattern = pattern.strip()
            
            # 解析必须包含关键词 (+关键字)
            if pattern.startswith('+'):
                keywords = self._extract_keywords(pattern[1:])
                if keywords:
                    self.rules.append(KeywordRule(
                        rule_type='required',
                        keywords=keywords,
                        weight=2.0  # 必须关键词权重更高
                    ))
            
            # 解析排除关键词 (!关键字)
            elif pattern.startswith('!') or pattern.startswith('-'):
                keywords = self._extract_keywords(pattern[1:])
                if keywords:
                    self.rules.append(KeywordRule(
                        rule_type='exclude',
                        keywords=keywords,
                        weight=0.1  # 排除关键词权重很低
                    ))
            
            # 解析普通关键词
            else:
                keywords = self._extract_keywords(pattern)
                if keywords:
                    self.rules.append(KeywordRule(
                        rule_type='normal',
                        keywords=keywords,
                        weight=1.0
                    ))
        
        logger.debug(f"Parsed {len(self.rules)} keyword rules")
    
    def _extract_keywords(self, pattern: str) -> List[str]:
        """
        从模式中提取关键词
        
        Args:
            pattern: 关键词模式
            
        Returns:
            List[str]: 关键词列表
        """
        # 支持多种分隔符
        separators = [',', ';', '，', '；', ' ', '|']
        
        # 尝试不同的分隔符
        for sep in separators:
            if sep in pattern:
                keywords = [kw.strip() for kw in pattern.split(sep) if kw.strip()]
                if keywords:
                    return keywords
        
        # 如果没有分隔符，整个作为一个关键词
        return [pattern] if pattern else []
    
    def filter_items(self, items: List[TrendItem]) -> List[TrendItem]:
        """
        过滤趋势项目
        
        Args:
            items: 原始趋势项目列表
            
        Returns:
            List[TrendItem]: 过滤后的项目列表
        """
        if not self.rules:
            logger.debug("No keyword rules, returning all items")
            return items
        
        filtered_items = []
        for item in items:
            match_score = self._calculate_match_score(item)
            if match_score > 0:
                # 可以通过match_score进行排序或过滤
                filtered_items.append(item)
        
        logger.info(f"Filtered: {len(items)} -> {len(filtered_items)} items")
        return filtered_items
    
    def _calculate_match_score(self, item: TrendItem) -> float:
        """
        计算匹配分数
        
        Args:
            item: 趋势项目
            
        Returns:
            float: 匹配分数 (0表示不匹配，>0表示匹配程度)
        """
        # 提取可搜索的文本
        searchable_text = self._extract_searchable_text(item)
        
        # 检查排除规则
        for rule in self.rules:
            if rule.rule_type == 'exclude':
                if rule.pattern and rule.pattern.search(searchable_text):
                    return 0  # 排除规则匹配，直接返回0
        
        # 计算匹配分数
        total_score = 0.0
        required_matched = True
        normal_matched = False
        
        for rule in self.rules:
            if rule.rule_type == 'required':
                # 必须包含的规则
                if rule.pattern and rule.pattern.search(searchable_text):
                    total_score += rule.weight
                else:
                    required_matched = False
                    break  # 必须规则不匹配，直接返回0
            
            elif rule.rule_type == 'normal':
                # 普通匹配规则
                if rule.pattern and rule.pattern.search(searchable_text):
                    total_score += rule.weight
                    normal_matched = True
        
        # 最终分数计算
        if not required_matched:
            return 0
        
        if not normal_matched and not any(r.rule_type == 'required' for r in self.rules):
            return 0
        
        return total_score
    
    def _extract_searchable_text(self, item: TrendItem) -> str:
        """
        提取可搜索的文本
        
        Args:
            item: 趋势项目
            
        Returns:
            str: 可搜索的文本
        """
        # 合并多个字段的文本
        text_parts = [item.title, item.summary or ""]
        
        # 添加关键词
        if item.keywords:
            text_parts.extend(item.keywords)
        
        # 合并文本
        combined_text = " ".join(text_parts)
        
        # 清理文本
        cleaned_text = self._clean_text(combined_text)
        
        return cleaned_text
    
    def _clean_text(self, text: str) -> str:
        """
        清理文本，移除URL和HTML标签
        
        Args:
            text: 原始文本
            
        Returns:
            str: 清理后的文本
        """
        # 移除URL
        text = self.url_pattern.sub(' ', text)
        
        # 移除HTML标签
        text = self.html_pattern.sub(' ', text)
        
        # 标准化空白字符
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def get_keyword_statistics(self) -> Dict[str, any]:
        """
        获取关键词统计信息
        
        Returns:
            Dict: 统计信息
        """
        stats = {
            'total_rules': len(self.rules),
            'rules_by_type': {},
            'total_keywords': 0,
            'unique_keywords': set()
        }
        
        for rule in self.rules:
            rule_type = rule.rule_type
            if rule_type not in stats['rules_by_type']:
                stats['rules_by_type'][rule_type] = 0
            stats['rules_by_type'][rule_type] += 1
            stats['total_keywords'] += len(rule.keywords)
            stats['unique_keywords'].update(rule.keywords)
        
        stats['unique_keywords'] = list(stats['unique_keywords'])
        stats['unique_keyword_count'] = len(stats['unique_keywords'])
        
        return stats
    
    def add_keyword_pattern(self, pattern: str) -> bool:
        """
        添加新的关键词模式
        
        Args:
            pattern: 关键词模式
            
        Returns:
            bool: 是否添加成功
        """
        if not pattern or not pattern.strip():
            return False
        
        pattern = pattern.strip()
        
        # 解析并添加规则
        if pattern.startswith('+'):
            keywords = self._extract_keywords(pattern[1:])
            if keywords:
                self.rules.append(KeywordRule(
                    rule_type='required',
                    keywords=keywords,
                    weight=2.0
                ))
                logger.info(f"Added required keyword rule: {keywords}")
                return True
        
        elif pattern.startswith('!') or pattern.startswith('-'):
            keywords = self._extract_keywords(pattern[1:])
            if keywords:
                self.rules.append(KeywordRule(
                    rule_type='exclude',
                    keywords=keywords,
                    weight=0.1
                ))
                logger.info(f"Added exclude keyword rule: {keywords}")
                return True
        
        else:
            keywords = self._extract_keywords(pattern)
            if keywords:
                self.rules.append(KeywordRule(
                    rule_type='normal',
                    keywords=keywords,
                    weight=1.0
                ))
                logger.info(f"Added normal keyword rule: {keywords}")
                return True
        
        return False
    
    def remove_keyword_pattern(self, pattern: str) -> bool:
        """
        移除关键词模式
        
        Args:
            pattern: 要移除的模式
            
        Returns:
            bool: 是否移除成功
        """
        original_count = len(self.rules)
        
        # 解析模式以确定要移除的关键词
        if pattern.startswith('+'):
            keywords = set(self._extract_keywords(pattern[1:]))
            rule_type = 'required'
        elif pattern.startswith('!') or pattern.startswith('-'):
            keywords = set(self._extract_keywords(pattern[1:]))
            rule_type = 'exclude'
        else:
            keywords = set(self._extract_keywords(pattern))
            rule_type = 'normal'
        
        # 移除匹配的规则
        self.rules = [
            rule for rule in self.rules
            if not (
                rule.rule_type == rule_type and
                set(rule.keywords) == keywords
            )
        ]
        
        removed_count = original_count - len(self.rules)
        if removed_count > 0:
            logger.info(f"Removed {removed_count} keyword rules matching: {pattern}")
            return True
        
        return False
    
    def update_keyword_patterns(self, patterns: List[str]):
        """
        更新所有关键词模式
        
        Args:
            patterns: 新的关键词模式列表
        """
        self.rules.clear()
        self._parse_keyword_patterns(patterns)
        logger.info(f"Updated keyword patterns: {len(self.rules)} rules")
    
    def test_pattern(self, pattern: str, test_text: str) -> Dict[str, any]:
        """
        测试关键词模式
        
        Args:
            pattern: 关键词模式
            test_text: 测试文本
            
        Returns:
            Dict: 测试结果
        """
        # 创建临时过滤器
        temp_filter = KeywordFilter([pattern])
        
        # 创建测试项目
        test_item = TrendItem(
            id="test",
            title=test_text,
            summary="",
            url="",
            platform="test",
            trend_type=None
        )
        
        # 计算分数
        score = temp_filter._calculate_match_score(test_item)
        
        return {
            'pattern': pattern,
            'test_text': test_text,
            'match_score': score,
            'is_match': score > 0,
            'rules_applied': len(temp_filter.rules)
        }
    
    def get_matching_keywords(self, text: str) -> Dict[str, List[str]]:
        """
        获取文本中匹配的关键词
        
        Args:
            text: 要检查的文本
            
        Returns:
            Dict: 按规则类型分类的匹配关键词
        """
        result = {
            'normal': [],
            'required': [],
            'exclude': []
        }
        
        cleaned_text = self._clean_text(text)
        
        for rule in self.rules:
            if rule.pattern:
                matches = rule.pattern.findall(cleaned_text)
                if matches:
                    result[rule.rule_type].extend(list(set(matches)))
        
        # 去重
        for key in result:
            result[key] = list(set(result[key]))
        
        return result