#!/usr/bin/env python3
"""
TrendRadar Push Engine - 智能推送引擎

基于TrendRadar设计理念的三种推送模式：
1. 当日汇总(daily) - 按时推送每日热点趋势
2. 当前榜单(current) - 按时推送实时热点 
3. 增量监控(incremental) - 仅推送新增内容

核心设计原则：
- 智能去重避免重复推送
- 支持多种推送渠道
- 灵活的推送时间控制
- 智能内容筛选和格式化
"""

import time
import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, asdict
from loguru import logger

from ..models.trend_item import TrendItem, TrendType
from ..filters.keyword_filter import KeywordFilter
from ..channels.channel_manager import ChannelManager
from ..utils.formatter import PushFormatter


@dataclass
class PushContent:
    """推送内容"""
    title: str
    content: str
    items: List[TrendItem] 
    timestamp: datetime
    push_type: str  # daily, current, incremental
    total_items: int
    filtered_items: int


@dataclass
class PushRecord:
    """推送记录"""
    timestamp: datetime
    push_type: str
    items_count: int
    channels_sent: List[str]
    content_hash: str


class PushEngine:
    """智能推送引擎"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化推送引擎
        
        Args:
            config: 推送配置
        """
        self.config = config
        self.keyword_filter = KeywordFilter(config.get('keywords', []))
        self.channel_manager = ChannelManager()
        self.formatter = PushFormatter()
        
        # 推送记录存储
        self.push_history: Dict[str, List[PushRecord]] = {}
        self.content_cache: Set[str] = set()  # 内容哈希缓存，用于去重
        
        # 推送状态跟踪
        self.last_push_time: Dict[str, datetime] = {}
        self.last_data_snapshot: Dict[str, str] = {}  # 数据快照，用于增量比较
        
        # 初始化配置
        self._initialize_push_config()
        
        logger.info("PushEngine initialized")
    
    def _initialize_push_config(self):
        """初始化推送配置"""
        self.push_modes = {
            'daily': {
                'enabled': self.config.get('daily', {}).get('enabled', True),
                'schedule': self.config.get('daily', {}).get('schedule', '0 8 * * *'),  # 每天8点
                'time_window': self.config.get('daily', {}).get('time_window', 24),  # 24小时窗口
                'min_items': self.config.get('daily', {}).get('min_items', 10),
                'max_items': self.config.get('daily', {}).get('max_items', 50)
            },
            'current': {
                'enabled': self.config.get('current', {}).get('enabled', True),
                'schedule': self.config.get('current', {}).get('schedule', '0 * * * *'),  # 每小时
                'time_window': self.config.get('current', {}).get('time_window', 1),  # 1小时窗口
                'min_items': self.config.get('current', {}).get('min_items', 5),
                'max_items': self.config.get('current', {}).get('max_items', 20)
            },
            'incremental': {
                'enabled': self.config.get('incremental', {}).get('enabled', True),
                'schedule': self.config.get('incremental', {}).get('schedule', '*/30 * * * *'),  # 每30分钟
                'time_window': self.config.get('incremental', {}).get('time_window', 0.5),  # 30分钟窗口
                'min_items': self.config.get('incremental', {}).get('min_items', 1),
                'max_items': self.config.get('incremental', {}).get('max_items', 15)
            }
        }
        
        self.global_config = {
            'max_total_items': self.config.get('global', {}).get('max_total_items', 100),
            'deduplication_enabled': self.config.get('global', {}).get('deduplication', True),
            'content_similarity_threshold': self.config.get('global', {}).get('similarity_threshold', 0.8),
            'channels': self.config.get('global', {}).get('channels', ['feishu']),
            'batch_size': self.config.get('global', {}).get('batch_size', 10)
        }
    
    async def process_push_cycle(self, push_type: str, trend_items: List[TrendItem]) -> bool:
        """
        处理推送周期
        
        Args:
            push_type: 推送类型 (daily/current/incremental)
            trend_items: 趋势项目列表
            
        Returns:
            bool: 是否成功执行推送
        """
        try:
            if not self.push_modes[push_type]['enabled']:
                logger.debug(f"Push mode {push_type} is disabled")
                return False
            
            logger.info(f"Processing push cycle for {push_type}")
            
            # 检查是否需要推送
            if not self._should_push(push_type, trend_items):
                logger.info(f"Push cycle for {push_type} skipped - conditions not met")
                return False
            
            # 筛选和去重内容
            filtered_items = await self._filter_and_deduplicate(push_type, trend_items)
            
            if not self._check_push_conditions(push_type, filtered_items):
                logger.info(f"Push cycle for {push_type} skipped - insufficient filtered content")
                return False
            
            # 生成推送内容
            push_content = self._generate_push_content(push_type, filtered_items)
            
            # 发送推送
            success = await self._send_push_notification(push_content)
            
            # 记录推送历史
            if success:
                self._record_push_history(push_type, push_content)
                self._update_data_snapshot(push_type, trend_items)
                
            return success
            
        except Exception as e:
            logger.error(f"Error processing push cycle for {push_type}: {e}")
            return False
    
    async def _filter_and_deduplicate(self, push_type: str, trend_items: List[TrendItem]) -> List[TrendItem]:
        """
        筛选和去重趋势项目
        
        Args:
            push_type: 推送类型
            trend_items: 原始趋势项目列表
            
        Returns:
            List[TrendItem]: 筛选后的趋势项目
        """
        # 1. 关键词过滤
        keyword_filtered = self.keyword_filter.filter_items(trend_items)
        logger.debug(f"Keyword filter: {len(trend_items)} -> {len(keyword_filtered)} items")
        
        # 2. 时间窗口过滤
        time_window = self.push_modes[push_type]['time_window']
        cutoff_time = datetime.now() - timedelta(hours=time_window)
        time_filtered = [
            item for item in keyword_filtered 
            if item.publish_time and item.publish_time >= cutoff_time
        ]
        logger.debug(f"Time filter: {len(keyword_filtered)} -> {len(time_filtered)} items")
        
        # 3. 去重处理
        if self.global_config['deduplication_enabled']:
            deduplicated = self._deduplicate_items(time_filtered)
            logger.debug(f"Deduplication: {len(time_filtered)} -> {len(deduplicated)} items")
        else:
            deduplicated = time_filtered
        
        # 4. 数量限制
        max_items = self.push_modes[push_type]['max_items']
        if len(deduplicated) > max_items:
            # 按热度排序
            deduplicated.sort(key=lambda x: x.rank_score, reverse=True)
            limited = deduplicated[:max_items]
        else:
            limited = deduplicated
        
        logger.debug(f"Final filtering result: {len(limited)} items for {push_type}")
        return limited
    
    def _deduplicate_items(self, items: List[TrendItem]) -> List[TrendItem]:
        """
        去重处理
        
        Args:
            items: 待去重的项目列表
            
        Returns:
            List[TrendItem]: 去重后的项目列表
        """
        seen_hashes = set()
        seen_titles = set()
        deduplicated = []
        
        for item in items:
            # 标题去重
            title_normalized = item.title.lower().strip()
            if title_normalized in seen_titles:
                continue
            seen_titles.add(title_normalized)
            
            # 内容哈希去重
            content_hash = self._calculate_content_hash(item)
            if content_hash in self.content_cache:
                logger.trace(f"Duplicate content found: {item.title}")
                continue
            
            seen_hashes.add(content_hash)
            self.content_cache.add(content_hash)
            deduplicated.append(item)
        
        # 清理过期的内容缓存（保持最近1000个）
        if len(self.content_cache) > 1000:
            excess = len(self.content_cache) - 800
            old_hashes = list(self.content_cache)[:excess]
            for old_hash in old_hashes:
                self.content_cache.discard(old_hash)
        
        return deduplicated
    
    def _calculate_content_hash(self, item: TrendItem) -> str:
        """
        计算内容哈希用于去重
        
        Args:
            item: 趋势项目
            
        Returns:
            str: 内容哈希
        """
        # 组合标题和主要内容生成哈希
        content_text = f"{item.title} {item.summary[:100]}"
        return hashlib.md5(content_text.encode()).hexdigest()[:16]
    
    def _should_push(self, push_type: str, trend_items: List[TrendItem]) -> bool:
        """
        判断是否应该执行推送
        
        Args:
            push_type: 推送类型
            trend_items: 趋势项目列表
            
        Returns:
            bool: 是否应该推送
        """
        # 检查推送间隔
        if push_type in self.last_push_time:
            time_diff = datetime.now() - self.last_push_time[push_type]
            min_interval = timedelta(minutes=15)  # 最小15分钟间隔
            if time_diff < min_interval:
                logger.debug(f"Push interval too short for {push_type}")
                return False
        
        # 对于增量推送，检查是否有新内容
        if push_type == 'incremental':
            return self._has_new_content(trend_items)
        
        return True
    
    def _has_new_content(self, trend_items: List[TrendItem]) -> bool:
        """
        检查是否有新内容（用于增量推送）
        
        Args:
            trend_items: 当前趋势项目列表
            
        Returns:
            bool: 是否有新内容
        """
        current_snapshot = self._create_data_snapshot(trend_items)
        last_snapshot = self.last_data_snapshot.get('incremental', '')
        
        return current_snapshot != last_snapshot
    
    def _create_data_snapshot(self, trend_items: List[TrendItem]) -> str:
        """
        创建数据快照
        
        Args:
            trend_items: 趋势项目列表
            
        Returns:
            str: 数据快照哈希
        """
        # 取前20个项目的标题和排名生成快照
        sorted_items = sorted(trend_items, key=lambda x: x.rank_score, reverse=True)[:20]
        snapshot_text = '\n'.join([f"{i+1}.{item.title}" for i, item in enumerate(sorted_items)])
        return hashlib.md5(snapshot_text.encode()).hexdigest()[:16]
    
    def _check_push_conditions(self, push_type: str, filtered_items: List[TrendItem]) -> bool:
        """
        检查推送条件
        
        Args:
            push_type: 推送类型
            filtered_items: 过滤后的项目列表
            
        Returns:
            bool: 是否满足推送条件
        """
        min_items = self.push_modes[push_type]['min_items']
        
        if len(filtered_items) < min_items:
            logger.info(f"Insufficient items for {push_type}: {len(filtered_items)} < {min_items}")
            return False
        
        return True
    
    def _generate_push_content(self, push_type: str, filtered_items: List[TrendItem]) -> PushContent:
        """
        生成推送内容
        
        Args:
            push_type: 推送类型
            filtered_items: 过滤后的项目列表
            
        Returns:
            PushContent: 推送内容对象
        """
        title = self._generate_title(push_type, filtered_items)
        content = self._format_content(push_type, filtered_items)
        
        return PushContent(
            title=title,
            content=content,
            items=filtered_items,
            timestamp=datetime.now(),
            push_type=push_type,
            total_items=len(filtered_items),
            filtered_items=len(filtered_items)
        )
    
    def _generate_title(self, push_type: str, items: List[TrendItem]) -> str:
        """
        生成推送标题
        
        Args:
            push_type: 推送类型
            items: 项目列表
            
        Returns:
            str: 推送标题
        """
        now = datetime.now()
        time_str = now.strftime("%Y-%m-%d %H:%M")
        
        if push_type == 'daily':
            return f"📊 热点日报 | {time_str} | {len(items)}条精选"
        elif push_type == 'current':
            return f"🔥 实时热点 | {time_str} | {len(items)}条更新"
        elif push_type == 'incremental':
            return f"⚡ 新增热点 | {time_str} | {len(items)}条发现"
        else:
            return f"📰 热点推送 | {time_str}"
    
    def _format_content(self, push_type: str, items: List[TrendItem]) -> str:
        """
        格式化推送内容
        
        Args:
            push_type: 推送类型
            items: 项目列表
            
        Returns:
            str: 格式化的内容
        """
        return self.formatter.format_push_content(push_type, items)
    
    async def _send_push_notification(self, push_content: PushContent) -> bool:
        """
        发送推送通知
        
        Args:
            push_content: 推送内容
            
        Returns:
            bool: 是否发送成功
        """
        try:
            success_count = 0
            total_channels = len(self.global_config['channels'])
            
            for channel in self.global_config['channels']:
                try:
                    success = await self.channel_manager.send_to_channel(
                        channel, 
                        push_content.title,
                        push_content.content,
                        push_content.items
                    )
                    if success:
                        success_count += 1
                        logger.info(f"Successfully sent to {channel}")
                    else:
                        logger.warning(f"Failed to send to {channel}")
                        
                except Exception as e:
                    logger.error(f"Error sending to {channel}: {e}")
            
            success_rate = success_count / total_channels if total_channels > 0 else 0
            logger.info(f"Push notification sent: {success_count}/{total_channels} channels successful")
            
            return success_rate > 0.5  # 超过50%的渠道成功就算成功
            
        except Exception as e:
            logger.error(f"Error sending push notification: {e}")
            return False
    
    def _record_push_history(self, push_type: str, push_content: PushContent):
        """
        记录推送历史
        
        Args:
            push_type: 推送类型
            push_content: 推送内容
        """
        if push_type not in self.push_history:
            self.push_history[push_type] = []
        
        record = PushRecord(
            timestamp=push_content.timestamp,
            push_type=push_type,
            items_count=push_content.total_items,
            channels_sent=self.global_config['channels'].copy(),
            content_hash=hashlib.md5(push_content.content.encode()).hexdigest()
        )
        
        self.push_history[push_type].append(record)
        self.last_push_time[push_type] = push_content.timestamp
        
        # 保持历史记录在合理范围内（每次类型保留最近20条）
        if len(self.push_history[push_type]) > 20:
            self.push_history[push_type] = self.push_history[push_type][-20:]
    
    def _update_data_snapshot(self, push_type: str, trend_items: List[TrendItem]):
        """
        更新数据快照
        
        Args:
            push_type: 推送类型
            trend_items: 趋势项目列表
        """
        self.last_data_snapshot[push_type] = self._create_data_snapshot(trend_items)
    
    async def get_push_statistics(self) -> Dict[str, Any]:
        """
        获取推送统计信息
        
        Returns:
            Dict[str, Any]: 统计信息
        """
        stats = {
            'total_pushes': 0,
            'last_24h_pushes': 0,
            'pushes_by_type': {},
            'success_rate': 0.0,
            'last_push_times': {},
            'cache_size': len(self.content_cache)
        }
        
        now = datetime.now()
        last_24h = now - timedelta(hours=24)
        
        for push_type, records in self.push_history.items():
            type_stats = {
                'total': len(records),
                'last_24h': 0,
                'success_rate': 0.0,
                'avg_items_per_push': 0.0
            }
            
            if records:
                recent_records = [r for r in records if r.timestamp >= last_24h]
                type_stats['last_24h'] = len(recent_records)
                
                total_items = sum(r.items_count for r in records)
                type_stats['avg_items_per_push'] = total_items / len(records)
                
                # 假设所有记录都是成功的（因为只记录成功的推送）
                type_stats['success_rate'] = 1.0
            
            stats['pushes_by_type'][push_type] = type_stats
            stats['total_pushes'] += type_stats['total']
            stats['last_24h_pushes'] += type_stats['last_24h']
        
        # 最近的推送时间
        for push_type in self.push_modes.keys():
            if push_type in self.last_push_time:
                stats['last_push_times'][push_type] = self.last_push_time[push_type].isoformat()
        
        return stats
    
    async def manual_push(self, push_type: str, trend_items: List[TrendItem], force: bool = False) -> bool:
        """
        手动触发推送
        
        Args:
            push_type: 推送类型
            trend_items: 趋势项目列表
            force: 是否强制推送（忽略常规检查）
            
        Returns:
            bool: 是否推送成功
        """
        if force:
            logger.info(f"Force triggering manual push for {push_type}")
            # 临时禁用推送间隔检查
            original_last_push = self.last_push_time.get(push_type)
            if push_type in self.last_push_time:
                del self.last_push_time[push_type]
        
        try:
            result = await self.process_push_cycle(push_type, trend_items)
            return result
        finally:
            if force and 'original_last_push' in locals():
                if original_last_push:
                    self.last_push_time[push_type] = original_last_push
    
    async def cleanup(self):
        """清理资源"""
        logger.info("Cleaning up PushEngine...")
        
        # 清理过期的内容缓存
        if len(self.content_cache) > 500:
            self.content_cache.clear()
            logger.info("Content cache cleared")
        
        # 清理过期的推送历史
        cutoff_date = datetime.now() - timedelta(days=7)
        for push_type in self.push_history:
            original_count = len(self.push_history[push_type])
            self.push_history[push_type] = [
                record for record in self.push_history[push_type]
                if record.timestamp >= cutoff_date
            ]
            removed = original_count - len(self.push_history[push_type])
            if removed > 0:
                logger.info(f"Cleaned up {removed} old records for {push_type}")
        
        logger.info("PushEngine cleanup completed")