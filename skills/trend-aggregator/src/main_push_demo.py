#!/usr/bin/env python3
"""
TrendRadar Push System Demo

演示完整的推送系统功能：
1. 数据采集和聚合
2. 关键词过滤
3. 智能推送（三种模式）
4. 多渠道发送
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.aggregator_new import TrendAggregator
from src.models.trend_item import TrendItem, TrendType
from loguru import logger


def load_config() -> Dict[str, Any]:
    """加载配置"""
    return {
        # 平台配置
        'platforms': {
            'weibo': {'enabled': True},
            'zhihu': {'enabled': True},
            'baidu': {'enabled': True}
        },
        
        # 推送配置
        'push': {
            'daily': {
                'enabled': True,
                'schedule': '0 8 * * *',
                'time_window': 24,
                'min_items': 3,
                'max_items': 10,
                'channels': ['feishu'],
                'format': 'markdown'
            },
            'current': {
                'enabled': True,
                'schedule': '0 * * * *',
                'time_window': 1,
                'min_items': 2,
                'max_items': 8,
                'channels': ['feishu'],
                'format': 'card'
            },
            'incremental': {
                'enabled': True,
                'schedule': '*/30 * * * *',
                'time_window': 0.5,
                'min_items': 1,
                'max_items': 5,
                'channels': ['feishu'],
                'format': 'text'
            },
            'global': {
                'deduplication': True,
                'similarity_threshold': 0.8,
                'max_total_items': 100,
                'batch_size': 10,
                'retry_failed_channels': True,
                'push_timeout': 30,
                'channels': ['feishu']
            }
        },
        
        # 关键词配置
        'keywords': {
            'patterns': [
                '人工智能',
                '科技 创新',
                '+腾讯',
                '-广告',
                '区块链 挖矿 -骗局'
            ],
            'filtering': {
                'enabled': True,
                'strict_mode': False,
                'case_sensitive': False,
                'min_match_score': 1.0
            }
        },
        
        # 渠道配置（简化版，仅用于演示）
        'channels': {
            'feishu': {
                'enabled': True,
                'webhook_url': 'https://open.feishu.cn/open-apis/bot/v2/hook/your-webhook-url-here',
                'retry_count': 3,
                'timeout': 30,
                'formats': ['card', 'markdown']
            }
        },
        
        # 存储配置
        'storage': {
            'max_items': 1000
        },
        
        # AI配置
        'ai': {
            'enabled': True,
            'provider': 'openai'
        }
    }


def create_demo_items() -> list[TrendItem]:
    """创建演示用的趋势项目"""
    demo_items = [
        TrendItem(
            id="1",
            title="GPT-5即将发布：AI行业迎来重大突破",
            summary="OpenAI宣布GPT-5将在下月发布，性能提升显著",
            url="https://example.com/gpt5",
            platform="weibo",
            rank_score=95.5,
            publish_time=datetime.now(),
            trend_type=TrendType.BREAKING,
            keywords=["GPT-5", "OpenAI", "人工智能"]
        ),
        TrendItem(
            id="2",
            title="腾讯推出全新AI助手，功能强大",
            summary="腾讯最新AI助手正式上线，支持多模态交互",
            url="https://example.com/tencent-ai",
            platform="zhihu",
            rank_score=88.3,
            publish_time=datetime.now(),
            trend_type=TrendType.HOT,
            keywords=["腾讯", "AI助手", "多模态"]
        ),
        TrendItem(
            id="3",
            title="区块链技术在供应链管理中的应用",
            summary="区块链技术助力供应链透明化管理",
            url="https://example.com/blockchain-supply",
            platform="baidu",
            rank_score=76.2,
            publish_time=datetime.now(),
            trend_type=TrendType.TRENDING,
            keywords=["区块链", "供应链", "透明化"]
        ),
        TrendItem(
            id="4",
            title="某品牌虚假广告被查处",
            summary="市场监管局查处某知名品牌虚假宣传广告",
            url="https://example.com/fake-ad",
            platform="weibo",
            rank_score=65.1,
            publish_time=datetime.now(),
            trend_type=TrendType.NORMAL,
            keywords=["虚假广告", "查处", "市场监管局"]
        ),
        TrendItem(
            id="5",
            title="科技创新推动产业升级",
            summary="新一轮科技创新浪潮推动传统产业数字化升级",
            url="https://example.com/tech-innovation",
            platform="zhihu",
            rank_score=82.7,
            publish_time=datetime.now(),
            trend_type=TrendType.TRENDING,
            keywords=["科技创新", "产业升级", "数字化"]
        )
    ]
    
    return demo_items


async def demo_push_system():
    """演示推送系统"""
    logger.info("=== TrendRadar Push System Demo ===")
    
    # 初始化聚合器
    config = load_config()
    aggregator = TrendAggregator(config)
    
    logger.info("✅ TrendAggregator initialized")
    
    # 创建演示数据
    demo_items = create_demo_items()
    aggregator._add_trend_items(demo_items)
    
    logger.info(f"✅ Added {len(demo_items)} demo items")
    
    # 演示关键词过滤
    logger.info("\n=== 关键词过滤演示 ===")
    original_count = len(aggregator.trend_items)
    filtered_items = aggregator.keyword_filter.filter_items(aggregator.trend_items)
    filtered_count = len(filtered_items)
    
    logger.info(f"原始项目: {original_count} -> 过滤后: {filtered_count}")
    
    # 显示过滤结果
    for item in filtered_items:
        logger.info(f"📌 {item.title} ({item.platform}) - Score: {item.rank_score}")
    
    # 演示推送引擎 - Daily模式
    logger.info("\n=== Daily推送模式演示 ===")
    daily_success = await aggregator.push_engine.process_push_cycle('daily', filtered_items)
    logger.info(f"Daily推送结果: {'✅ 成功' if daily_success else '❌ 失败'}")
    
    # 演示推送引擎 - Current模式
    logger.info("\n=== Current推送模式演示 ===")
    current_success = await aggregator.push_engine.process_push_cycle('current', filtered_items)
    logger.info(f"Current推送结果: {'✅ 成功' if current_success else '❌ 失败'}")
    
    # 演示推送引擎 - Incremental模式
    logger.info("\n=== Incremental推送模式演示 ===")
    incremental_success = await aggregator.push_engine.process_push_cycle('incremental', filtered_items)
    logger.info(f"Incremental推送结果: {'✅ 成功' if incremental_success else '❌ 失败'}")
    
    # 添加新项目，测试增量检测
    logger.info("\n=== 增量检测演示 ===")
    new_item = TrendItem(
        id="6",
        title="重大科技新闻：量子计算机突破",
        summary="新型量子计算机实现重大技术突破",
        url="https://example.com/quantum",
        platform="baidu",
        rank_score=90.0,
        publish_time=datetime.now(),
        trend_type=TrendType.BREAKING,
        keywords=["量子计算机", "技术突破", "科技"]
    )
    
    aggregator._add_trend_items([new_item])
    logger.info("✅ 添加了新的热点项目")
    
    # 再次测试增量推送
    incremental_success_2 = await aggregator.push_engine.process_push_cycle('incremental', aggregator.trend_items)
    logger.info(f"增量推送新内容: {'✅ 成功' if incremental_success_2 else '❌ 失败'}")
    
    # 获取推送统计
    logger.info("\n=== 推送统计信息 ===")
    stats = await aggregator.push_engine.get_push_statistics()
    
    logger.info(f"总推送次数: {stats['total_pushes']}")
    logger.info(f"最近24小时推送: {stats['last_24h_pushes']}")
    logger.info(f"内容缓存大小: {stats['cache_size']}")
    
    for push_type, type_stats in stats['pushes_by_type'].items():
        logger.info(f"{push_type}: {type_stats['total']}次推送, 平均{type_stats['avg_items_per_push']:.1f}条/次")
    
    # 渠道状态检查
    logger.info("\n=== 渠道状态检查 ===")
    channel_status = aggregator.channel_manager.get_channel_status()
    for channel, status in channel_status.items():
        logger.info(f"{channel}: {'✅ 有效' if status['valid'] else '❌ 无效'} | {'🟢 启用' if status['enabled'] else '🔴 禁用'}")
    
    # 关键词统计
    logger.info("\n=== 关键词统计 ===")
    keyword_stats = aggregator.keyword_filter.get_keyword_statistics()
    logger.info(f"总规则数: {keyword_stats['total_rules']}")
    logger.info(f"总关键词数: {keyword_stats['total_keywords']}")
    logger.info(f"唯一关键词数: {keyword_stats['unique_keyword_count']}")
    
    for rule_type, count in keyword_stats['rules_by_type'].items():
        logger.info(f"{rule_type}类型规则: {count}个")
    
    # 获取完整统计
    logger.info("\n=== 系统完整统计 ===")
    full_stats = await aggregator.get_statistics()
    
    logger.info(f"总项目数: {full_stats['total_items']}")
    logger.info(f"平台分布: {full_stats['platform_distribution']}")
    logger.info(f"类型分布: {full_stats['type_distribution']}")
    logger.info(f"平台数量: {full_stats['platforms_count']}")
    
    await aggregator.stop()
    logger.info("\n=== Demo完成 ===")


async def demo_push_content_formats():
    """演示不同推送内容格式"""
    logger.info("\n=== 推送内容格式演示 ===")
    
    from src.utils.formatter import PushFormatter
    
    formatter = PushFormatter()
    demo_items = create_demo_items()[:3]  # 取前3个项目演示
    
    # Markdown格式
    logger.info("\n--- Markdown格式 ---")
    markdown_content = formatter.format_push_content('daily', demo_items, 'markdown')
    logger.info(markdown_content[:500] + "...")  # 只显示前500字符
    
    # HTML格式
    logger.info("\n--- HTML格式 ---")
    html_content = formatter.format_push_content('current', demo_items, 'html')
    logger.info(html_content[:300] + "...")  # 只显示前300字符
    
    # 纯文本格式
    logger.info("\n--- 纯文本格式 ---")
    text_content = formatter.format_push_content('incremental', demo_items, 'text')
    logger.info(text_content)
    
    # 飞书卡片格式
    logger.info("\n--- 飞书卡片格式 ---")
    feishu_card = formatter.format_feishu_card('daily', demo_items)
    logger.info(f"卡片标题: {feishu_card['header']['title']['content']['text']}")
    logger.info(f"元素数量: {len(feishu_card['elements'])}")
    
    # Telegram格式
    logger.info("\n--- Telegram格式 ---")
    telegram_content = formatter.format_telegram_message('current', demo_items)
    logger.info(telegram_content[:300] + "...")


async def demo_keyword_filter():
    """演示关键词过滤器功能"""
    logger.info("\n=== 关键词过滤器演示 ===")
    
    from src.filters.keyword_filter import KeywordFilter
    
    # 创建过滤器
    patterns = [
        "人工智能 科技",         # 普通关键词 (OR逻辑)
        "+腾讯",                # 必须包含
        "-广告 欺骗",           # 排除关键词
        "区块链"                # 普通关键词
    ]
    
    keyword_filter = KeywordFilter(patterns)
    
    # 测试文本
    test_texts = [
        "人工智能技术的发展趋势",      # 应该匹配 (包含人工智能)
        "腾讯推出新的AI产品",          # 应该匹配 (包含腾讯)
        "某公司虚假广告被查处",       # 不应该匹配 (包含广告)
        "区块链技术在供应链中的应用",  # 应该匹配 (包含区块链)
        "人工智能驱动的区块链解决方案"  # 应该匹配 (包含人工智能和区块链)
    ]
    
    for i, text in enumerate(test_texts, 1):
        # 创建测试项目
        test_item = TrendItem(
            id=f"test_{i}",
            title=text,
            summary="",
            url="",
            platform="test",
            trend_type=None
        )
        
        # 测试过滤
        score = keyword_filter._calculate_match_score(test_item)
        is_match = score > 0
        
        logger.info(f"{i}. {text}")
        logger.info(f"   匹配分数: {score:.2f} | {'✅ 匹配' if is_match else '❌ 不匹配'}")
        
        # 显示匹配的关键词
        if is_match:
            matching_keywords = keyword_filter.get_matching_keywords(text)
            for rule_type, keywords in matching_keywords.items():
                if keywords:
                    logger.info(f"   {rule_type}: {keywords}")
    
    # 测试模式性能
    logger.info(f"\n关键词统计: {keyword_filter.get_keyword_statistics()}")


async def main():
    """主函数"""
    logger.info("🚀 启动 TrendRadar Push System 演示")
    
    try:
        # 演示推送系统
        await demo_push_system()
        
        # 演示内容格式
        await demo_push_content_formats()
        
        # 演示关键词过滤
        await demo_keyword_filter()
        
        logger.info("🎉 所有演示完成！")
        
    except Exception as e:
        logger.error(f"演示过程中出错: {e}")
        raise


if __name__ == "__main__":
    # 设置日志级别
    logger.remove()
    logger.add(sys.stdout, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>")
    
    # 运行演示
    asyncio.run(main())