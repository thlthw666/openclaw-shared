#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TrendRadar 核心聚合引擎
完全复刻TrendRadar的热点聚合功能

作者: OpenClaw AI
版本: 1.0.0
"""

import asyncio
import aiohttp
import yaml
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from bs4 import BeautifulSoup
import sqlite3
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class TrendItem:
    """热点项数据结构"""
    title: str
    platform: str
    rank: int
    url: str
    score: float
    timestamp: datetime
    content_type: str = "hot"
    description: str = ""
    
    def to_dict(self) -> dict:
        """转换为字典"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

class TrendAggregator:
    """热点聚合器核心类"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path or "config/platforms.yaml"
        self.config = self._load_config()
        self.session = None
        self.db_path = "data/trend_data.db"
        self._init_database()
        
    def _load_config(self) -> dict:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return {}
    
    def _init_database(self):
        """初始化数据库"""
        Path("data").mkdir(exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trend_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                platform TEXT NOT NULL,
                rank INTEGER,
                url TEXT,
                score REAL,
                timestamp DATETIME,
                content_type TEXT,
                description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_platform_timestamp 
            ON trend_items(platform, timestamp)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_score 
            ON trend_items(score)
        ''')
        
        conn.commit()
        conn.close()
        
    async def _create_session(self):
        """创建HTTP会话"""
        if self.session is None:
            timeout = aiohttp.ClientTimeout(total=30)
            headers = {
                'User-Agent': self.config.get('global', {}).get('user_agent', 
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36')
            }
            self.session = aiohttp.ClientSession(timeout=timeout, headers=headers)
    
    async def _fetch_url(self, url: str, platform: str) -> Optional[str]:
        """获取URL内容"""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.text()
                else:
                    logger.warning(f"{platform} 请求失败: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"{platform} 请求异常: {e}")
            return None
    
    def _parse_weibo_hot(self, html: str) -> List[TrendItem]:
        """解析微博热搜"""
        items = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 查找热搜条目
            hot_items = soup.find_all('tr')
            
            for i, item in enumerate(hot_items[:50], 1):  # 取前50条
                try:
                    link = item.find('a')
                    if link:
                        title = link.get_text(strip=True)
                        href = link.get('href', '')
                        
                        if title and not title.startswith('#'):
                            trend_item = TrendItem(
                                title=title,
                                platform="weibo",
                                rank=i,
                                url=href,
                                score=self._calculate_score(i, "weibo"),
                                timestamp=datetime.now()
                            )
                            items.append(trend_item)
                except Exception as e:
                    logger.debug(f"解析微博条目失败: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"解析微博热搜失败: {e}")
            
        return items
    
    def _parse_zhihu_hot(self, html: str) -> List[TrendItem]:
        """解析知乎热榜"""
        items = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 查找热榜条目
            hot_items = soup.find_all(attrs={"data-za-detail-view-element_name": "Title"})
            
            for i, item in enumerate(hot_items[:50], 1):
                try:
                    title = item.get_text(strip=True)
                    
                    if title:
                        trend_item = TrendItem(
                            title=title,
                            platform="zhihu", 
                            rank=i,
                            url="",
                            score=self._calculate_score(i, "zhihu"),
                            timestamp=datetime.now()
                        )
                        items.append(trend_item)
                        
                except Exception as e:
                    logger.debug(f"解析知乎条目失败: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"解析知乎热榜失败: {e}")
            
        return items
    
    def _parse_baidu_hot(self, html: str) -> List[TrendItem]:
        """解析百度热搜"""
        items = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 查找热搜条目
            hot_items = soup.find_all(class_="content_1YWBm")
            
            for i, item in enumerate(hot_items[:50], 1):
                try:
                    title = item.get_text(strip=True)
                    
                    if title:
                        trend_item = TrendItem(
                            title=title,
                            platform="baidu_hot",
                            rank=i,
                            url="",
                            score=self._calculate_score(i, "baidu_hot"),
                            timestamp=datetime.now()
                        )
                        items.append(trend_item)
                        
                except Exception as e:
                    logger.debug(f"解析百度条目失败: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"解析百度热搜失败: {e}")
            
        return items
    
    def _calculate_score(self, rank: int, platform: str) -> float:
        """计算热点评分 - 复刻TrendRadar算法"""
        # 获取平台质量分
        platform_scores = self.config.get('platform_quality_scores', {})
        quality_score = platform_scores.get(platform, 0.5)
        
        # 排名权重 (60%)
        rank_weights = self.config.get('weight_config', {}).get('rank_weight', 0.6)
        rank_score = self._get_rank_score(rank) * rank_weights
        
        # 持续性权重 (30%) - 简化实现，实际需要历史数据
        persistence_score = 0.8 * self.config.get('weight_config', {}).get('persistence_weight', 0.3)
        
        # 质量权重 (10%)
        quality_weight = self.config.get('weight_config', {}).get('quality_weight', 0.1)
        quality_contribution = quality_score * quality_weight
        
        total_score = rank_score + persistence_score + quality_contribution
        return round(total_score, 2)
    
    def _get_rank_score(self, rank: int) -> float:
        """根据排名计算分数"""
        rank_mapping = {
            1: 1.0, 2: 0.95, 3: 0.9, 5: 0.85, 10: 0.8,
            20: 0.7, 30: 0.6, 50: 0.5, 100: 0.3
        }
        
        for r, score in sorted(rank_mapping.items()):
            if rank <= r:
                return score
        
        return 0.1  # 100名以后
    
    async def _fetch_platform_data(self, platform_name: str, platform_config: dict) -> List[TrendItem]:
        """获取单个平台数据"""
        if not platform_config.get('enabled', False):
            return []
        
        logger.info(f"开始获取 {platform_config.get('display_name', platform_name)} 数据...")
        
        html = await self._fetch_url(platform_config['base_url'], platform_name)
        if not html:
            return []
        
        # 根据平台选择解析方法
        if platform_name == "weibo":
            return self._parse_weibo_hot(html)
        elif platform_name == "zhihu":
            return self._parse_zhihu_hot(html)
        elif platform_name == "baidu_hot":
            return self._parse_baidu_hot(html)
        else:
            logger.warning(f"不支持的平台: {platform_name}")
            return []
    
    async def fetch_all_platforms(self) -> List[TrendItem]:
        """获取所有平台数据"""
        await self._create_session()
        
        all_items = []
        platforms = self.config.get('platforms', {})
        
        # 收集所有异步任务
        tasks = []
        for category, platform_list in platforms.items():
            for platform_config in platform_list:
                task = self._fetch_platform_data(platform_config['name'], platform_config)
                tasks.append(task)
        
        # 并发执行
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理结果
        for result in results:
            if isinstance(result, list):
                all_items.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"平台数据获取异常: {result}")
        
        # 按评分排序
        all_items.sort(key=lambda x: x.score, reverse=True)
        
        logger.info(f"共获取到 {len(all_items)} 条热点数据")
        return all_items
    
    def save_items(self, items: List[TrendItem]):
        """保存热点项到数据库"""
        if not items:
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for item in items:
            cursor.execute('''
                INSERT INTO trend_items 
                (title, platform, rank, url, score, timestamp, content_type, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                item.title, item.platform, item.rank, item.url,
                item.score, item.timestamp, item.content_type, item.description
            ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"保存了 {len(items)} 条热点数据到数据库")
    
    def get_recent_items(self, hours: int = 24, limit: int = 100) -> List[TrendItem]:
        """获取最近的热点数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        cursor.execute('''
            SELECT title, platform, rank, url, score, timestamp, content_type, description
            FROM trend_items 
            WHERE timestamp > ?
            ORDER BY score DESC
            LIMIT ?
        ''', (cutoff_time.isoformat(), limit))
        
        items = []
        for row in cursor.fetchall():
            item = TrendItem(
                title=row[0],
                platform=row[1], 
                rank=row[2],
                url=row[3],
                score=row[4],
                timestamp=datetime.fromisoformat(row[5]),
                content_type=row[6],
                description=row[7]
            )
            items.append(item)
        
        conn.close()
        return items
    
    def get_platform_stats(self, hours: int = 24) -> dict:
        """获取平台统计信息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        cursor.execute('''
            SELECT platform, COUNT(*) as count, AVG(score) as avg_score
            FROM trend_items 
            WHERE timestamp > ?
            GROUP BY platform
            ORDER BY count DESC
        ''', (cutoff_time.isoformat(),))
        
        stats = {}
        for row in cursor.fetchall():
            stats[row[0]] = {
                'count': row[1],
                'avg_score': round(row[2], 2)
            }
        
        conn.close()
        return stats
    
    async def close(self):
        """关闭会话"""
        if self.session:
            await self.session.close()

# 使用示例
async def main():
    """主函数示例"""
    aggregator = TrendAggregator()
    
    try:
        # 获取所有平台数据
        items = await aggregator.fetch_all_platforms()
        
        # 保存到数据库
        aggregator.save_items(items)
        
        # 获取最近24小时数据
        recent_items = aggregator.get_recent_items(hours=24, limit=50)
        
        # 获取平台统计
        stats = aggregator.get_platform_stats(hours=24)
        
        print(f"最近24小时热点数据: {len(recent_items)} 条")
        print(f"平台统计: {stats}")
        
    finally:
        await aggregator.close()

if __name__ == "__main__":
    asyncio.run(main())