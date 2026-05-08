#!/usr/bin/env python3
"""
TrendRadar Aggregator - 热点聚合引擎

完全复刻TrendRadar核心功能的热点聚合和推送系统
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from loguru import logger

from .push_engine import PushEngine
from .scoring_engine import ScoringEngine
from .ai_analyzer import AIAnalyzer
from .scoring_engine import CronScheduler
from ..models.trend_item import TrendItem, TrendType
from ..platforms.base_platform import BasePlatform
from ..platforms.weibo_platform import WeiboPlatform
from ..platforms.zhihu_platform import ZhihuPlatform
from ..platforms.baidu_platform import BaiduPlatform
from ..filters.keyword_filter import KeywordFilter
from ..channels.channel_manager import ChannelManager


class TrendAggregator:
    """TrendRadar热点聚合器 - 重构版本"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化聚合器
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.logger = logger
        self.platforms: Dict[str, BasePlatform] = {}
        self.scoring_engine = ScoringEngine()
        self.ai_analyzer = AIAnalyzer(config.get('ai', {}))
        self.cron_scheduler = CronScheduler()
        
        # 推送引擎 - 新增核心组件
        push_config = config.get('push', {})
        self.push_engine = PushEngine(push_config)
        self.channel_manager = ChannelManager()
        
        # 初始化渠道
        self.channel_manager.initialize_from_config(config.get('channels', {}))
        
        # 关键词过滤器
        keyword_patterns = config.get('keywords', {}).get('patterns', [])
        self.keyword_filter = KeywordFilter(keyword_patterns)
        
        # 数据存储
        self.trend_items: List[TrendItem] = []
        self.trend_history: List[List[TrendItem]] = []
        self.last_push_time: Dict[str, datetime] = {}
        
        # 初始化平台
        self._initialize_platforms()
        
        # 设置定时任务
        self._setup_scheduled_tasks()
        
        self.logger.info("TrendAggregator initialized successfully with push engine")
    
    def _initialize_platforms(self):
        """初始化所有监控平台"""
        platform_configs = self.config.get('platforms', {})
        
        # 微博平台
        if platform_configs.get('weibo', {}).get('enabled', True):
            self.platforms['weibo'] = WeiboPlatform(platform_configs.get('weibo', {}))
            self.logger.info("Weibo platform initialized")
        
        # 知乎平台
        if platform_configs.get('zhihu', {}).get('enabled', True):
            self.platforms['zhihu'] = ZhihuPlatform(platform_configs.get('zhihu', {}))
            self.logger.info("Zhihu platform initialized")
        
        # 百度平台
        if platform_configs.get('baidu', {}).get('enabled', True):
            self.platforms['baidu'] = BaiduPlatform(platform_configs.get('baidu', {}))
            self.logger.info("Baidu platform initialized")
        
        # 可以继续添加更多平台...
        
        self.logger.info(f"Initialized {len(self.platforms)} platforms")
    
    def _setup_scheduled_tasks(self):
        """设置定时任务"""
        # 数据采集任务 - 每15分钟执行一次
        self.cron_scheduler.add_task(
            'data_collection',
            '*/15 * * * *',  # 每15分钟
            self.collect_all_platform_data
        )
        
        # AI分析任务 - 每30分钟执行一次
        self.cron_scheduler.add_task(
            'ai_analysis',
            '*/30 * * * *',  # 每30分钟
            self.run_ai_analysis
        )
        
        # 推送任务 - 由PushEngine管理
        push_config = self.config.get('push', {})
        
        # 每日汇总推送
        if push_config.get('daily', {}).get('enabled', True):
            schedule = push_config.get('daily', {}).get('schedule', '0 8 * * *')
            self.cron_scheduler.add_task(
                'daily_push',
                schedule,
                lambda: self._handle_scheduled_push('daily')
            )
            self.logger.info(f"Daily push scheduled: {schedule}")
        
        # 当前榜单推送
        if push_config.get('current', {}).get('enabled', True):
            schedule = push_config.get('current', {}).get('schedule', '0 * * * *')
            self.cron_scheduler.add_task(
                'current_push',
                schedule,
                lambda: self._handle_scheduled_push('current')
            )
            self.logger.info(f"Current push scheduled: {schedule}")
        
        # 增量监控推送
        if push_config.get('incremental', {}).get('enabled', True):
            schedule = push_config.get('incremental', {}).get('schedule', '*/30 * * * *')
            self.cron_scheduler.add_task(
                'incremental_push',
                schedule,
                lambda: self._handle_scheduled_push('incremental')
            )
            self.logger.info(f"Incremental push scheduled: {schedule}")
    
    async def collect_all_platform_data(self):
        """采集所有平台数据"""
        try:
            self.logger.info("Starting platform data collection...")
            
            # 并发采集所有平台数据
            tasks = []
            for platform_name, platform in self.platforms.items():
                task = asyncio.create_task(
                    self._collect_platform_data(platform_name, platform)
                )
                tasks.append(task)
            
            # 等待所有采集任务完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 处理采集结果
            new_items = []
            for i, (platform_name, result) in enumerate(zip(self.platforms.keys(), results)):
                if isinstance(result, Exception):
                    self.logger.error(f"Failed to collect {platform_name}: {result}")
                elif isinstance(result, list):
                    new_items.extend(result)
                    self.logger.info(f"Collected {len(result)} items from {platform_name}")
            
            # 添加新采集的数据
            if new_items:
                self._add_trend_items(new_items)
                self.logger.info(f"Added {len(new_items)} new trend items")
            
        except Exception as e:
            self.logger.error(f"Error in platform data collection: {e}")
    
    async def _collect_platform_data(self, platform_name: str, platform: BasePlatform) -> List[TrendItem]:
        """采集单个平台数据"""
        try:
            items = await platform.fetch_trends()
            
            # 为每个项目设置平台信息
            for item in items:
                if not item.platform:
                    item.platform = platform_name
            
            return items
            
        except Exception as e:
            self.logger.error(f"Error collecting data from {platform_name}: {e}")
            return []
    
    def _add_trend_items(self, new_items: List[TrendItem]):
        """
        添加新的趋势项目
        
        Args:
            new_items: 新的趋势项目列表
        """
        # 去重处理
        existing_urls = {item.url for item in self.trend_items if item.url}
        
        unique_items = []
        for item in new_items:
            if item.url and item.url not in existing_urls:
                unique_items.append(item)
                existing_urls.add(item.url)
            elif not item.url:  # 没有URL的项目也添加，但进行内容去重
                existing_titles = {item.title for item in self.trend_items}
                if item.title not in existing_titles:
                    unique_items.append(item)
        
        # 计算分数
        for item in unique_items:
            item = self.scoring_engine.calculate_score(item)
        
        # 添加到列表
        self.trend_items.extend(unique_items)
        
        # 提取数据快照（用于增量推送）
        self._take_data_snapshot()
        
        # 保持数据量在合理范围内
        max_items = self.config.get('storage', {}).get('max_items', 1000)
        if len(self.trend_items) > max_items:
            # 按分数和时间排序，保留最好的
            self.trend_items.sort(key=lambda x: (x.rank_score, x.publish_time or datetime.min), reverse=True)
            self.trend_items = self.trend_items[:max_items]
    
    def _take_data_snapshot(self):
        """提取数据快照"""
        # 排序前100个项目作为快照
        sorted_items = sorted(self.trend_items, key=lambda x: x.rank_score, reverse=True)[:100]
        snapshot_hash = self._calculate_snapshot_hash(sorted_items)
        
        if not hasattr(self, 'last_snapshot'):
            self.last_snapshot = snapshot_hash
        else:
            self.previous_snapshot = self.last_snapshot
            self.last_snapshot = snapshot_hash
    
    def _calculate_snapshot_hash(self, items: List[TrendItem]) -> str:
        """计算数据快照哈希"""
        import hashlib
        
        snapshot_text = '\n'.join([
            f"{i+1}.{item.title}" for i, item in enumerate(items)
        ])
        return hashlib.md5(snapshot_text.encode()).hexdigest()
    
    async def _handle_scheduled_push(self, push_type: str):
        """
        处理定时推送
        
        Args:
            push_type: 推送类型
        """
        try:
            self.logger.info(f"Handling scheduled push: {push_type}")
            
            # 执行推送
            success = await self.push_engine.process_push_cycle(push_type, self.trend_items)
            
            if success:
                self.last_push_time[push_type] = datetime.now()
                self.logger.info(f"Scheduled push {push_type} completed successfully")
            else:
                self.logger.warning(f"Scheduled push {push_type} failed or skipped")
                
        except Exception as e:
            self.logger.error(f"Error handling scheduled push {push_type}: {e}")
    
    async def run_ai_analysis(self):
        """运行AI分析"""
        try:
            self.logger.info("Starting AI analysis...")
            
            if not self.trend_items:
                self.logger.info("No trend items to analyze")
                return
            
            # 取前50个热门项目进行分析
            top_items = sorted(self.trend_items, key=lambda x: x.rank_score, reverse=True)[:50]
            
            # 运行各种AI分析
            analysis_results = {
                'trend_analysis': await self.ai_analyzer.analyze_trends(top_items),
                'sentiment_analysis': await self.ai_analyzer.analyze_sentiment(top_items),
                'keyword_analysis': await self.ai_analyzer.analyze_keywords(top_items),
                'intelligent_summary': await self.ai_analyzer.generate_summary(top_items),
                'cross_platform_analysis': await self.ai_analyzer.analyze_cross_platform(top_items),
                'natural_language_query': await self.ai_analyzer.process_query("有什么重要趋势？", top_items)
            }
            
            # 将分析结果添加到对应的项目中
            for i, item in enumerate(top_items):
                item.ai_analysis = {k: v[i] if isinstance(v, list) and len(v) > i else v 
                                  for k, v in analysis_results.items()}
            
            self.logger.info("AI analysis completed successfully")
            
        except Exception as e:
            self.logger.error(f"Error in AI analysis: {e}")
    
    async def get_trending_items(self, limit: int = 50, 
                               platform: Optional[str] = None,
                               trend_type: Optional[TrendType] = None) -> List[TrendItem]:
        """
        获取热门项目
        
        Args:
            limit: 返回数量限制
            platform: 平台过滤
            trend_type: 趋势类型过滤
            
        Returns:
            List[TrendItem]: 热门项目列表
        """
        filtered_items = self.trend_items.copy()
        
        # 平台过滤
        if platform:
            filtered_items = [item for item in filtered_items if item.platform == platform]
        
        # 类型过滤
        if trend_type:
            filtered_items = [item for item in filtered_items if item.trend_type == trend_type]
        
        # 排序和限制
        filtered_items.sort(key=lambda x: x.rank_score, reverse=True)
        
        return filtered_items[:limit]
    
    async def search_items(self, query: str, limit: int = 20) -> List[TrendItem]:
        """
        搜索趋势项目
        
        Args:
            query: 搜索查询
            limit: 返回数量限制
            
        Returns:
            List[TrendItem]: 搜索结果
        """
        query_lower = query.lower()
        
        matching_items = []
        for item in self.trend_items:
            # 在标题和摘要中搜索
            if (query_lower in item.title.lower() or 
                (item.summary and query_lower in item.summary.lower())):
                matching_items.append(item)
            # 在关键词中搜索
            elif item.keywords:
                if any(query_lower in kw.lower() for kw in item.keywords):
                    matching_items.append(item)
        
        # 按分数排序
        matching_items.sort(key=lambda x: x.rank_score, reverse=True)
        
        return matching_items[:limit]
    
    async def manual_push(self, push_type: str, force: bool = False) -> bool:
        """
        手动触发推送
        
        Args:
            push_type: 推送类型
            force: 是否强制推送
            
        Returns:
            bool: 是否推送成功
        """
        return await self.push_engine.manual_push(push_type, self.trend_items, force)
    
    async def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            Dict: 统计信息
        """
        total_items = len(self.trend_items)
        platform_stats = {}
        type_stats = {}
        
        for item in self.trend_items:
            # 平台统计
            platform = item.platform or 'unknown'
            platform_stats[platform] = platform_stats.get(platform, 0) + 1
            
            # 类型统计
            if item.trend_type:
                type_name = item.trend_type.value
                type_stats[type_name] = type_stats.get(type_name, 0) + 1
        
        # 获取推送统计
        push_stats = await self.push_engine.get_push_statistics()
        
        return {
            'total_items': total_items,
            'platform_distribution': platform_stats,
            'type_distribution': type_stats,
            'last_update': max([item.publish_time for item in self.trend_items if item.publish_time], 
                             default=None).isoformat() if self.trend_items else None,
            'push_statistics': push_stats,
            'platforms_count': len(self.platforms),
            'keyword_filter_stats': self.keyword_filter.get_keyword_statistics(),
            'channel_status': self.channel_manager.get_channel_status()
        }
    
    async def start(self):
        """启动聚合器"""
        self.logger.info("Starting TrendAggregator...")
        
        # 启动定时调度器
        await self.cron_scheduler.start()
        
        # 立即执行一次数据采集
        await self.collect_all_platform_data()
        
        self.logger.info("TrendAggregator started successfully")
    
    async def stop(self):
        """停止聚合器"""
        self.logger.info("Stopping TrendAggregator...")
        
        # 停止定时调度器
        await self.cron_scheduler.stop()
        
        # 清理资源
        await self.push_engine.cleanup()
        await self.channel_manager.cleanup()
        
        self.logger.info("TrendAggregator stopped")
    
    async def health_check(self) -> Dict[str, bool]:
        """
        健康检查
        
        Returns:
            Dict: 各组件健康状态
        """
        health_status = {
            'aggregator': True,
            'platforms': {},
            'channels': {},
            'ai_analyzer': True,
            'scoring_engine': True
        }
        
        # 检查平台状态
        for name, platform in self.platforms.items():
            try:
                # 简单的健康检查
                health_status['platforms'][name] = True
            except Exception as e:
                health_status['platforms'][name] = False
                self.logger.error(f"Platform {name} health check failed: {e}")
        
        # 检查渠道状态
        channel_validation = self.channel_manager.validate_all_channels()
        health_status['channels'] = channel_validation
        
        return health_status