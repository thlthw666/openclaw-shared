#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TrendRadar CLI 工具
完全复刻TrendRadar的命令行界面

作者: OpenClaw AI
版本: 1.0.0
"""

import asyncio
import argparse
import json
import yaml
import logging
import sys
from pathlib import Path
from datetime import datetime, timedelta

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from core.aggregator import TrendAggregator
from core.analyzer import TrendAnalyzer
from core.pusher import SmartPushSystem

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TrendAggregatorCLI:
    """TrendRadar命令行界面"""
    
    def __init__(self):
        self.aggregator = None
        self.analyzer = None
        self.pusher = None
        self.config_dir = Path(__file__).parent.parent / "config"
        
    def init(self):
        """初始化技能"""
        print("🚀 初始化 TrendRadar 技能...")
        
        # 创建必要的目录
        directories = ["data", "reports", "logs"]
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            print(f"✅ 创建目录: {directory}")
        
        # 下载默认配置
        self._download_default_configs()
        
        # 初始化成功信息
        print("\n🎉 TrendRadar 技能初始化完成!")
        print("\n📋 下一步操作:")
        print("1. 配置推送渠道:")
        print("   trend-aggregator push --add feishu --webhook YOUR_WEBHOOK_URL")
        print("2. 配置监控平台:")
        print("   trend-aggregator config --platforms weibo,zhihu,baidu")
        print("3. 启动监控:")
        print("   trend-aggregator start --mode current")
    
    def _download_default_configs(self):
        """下载默认配置文件"""
        base_config_url = "https://raw.githubusercontent.com/sansan0/TrendRadar/master/config/"
        
        configs = ["config.yaml", "frequency_words.txt"]
        
        for config_file in configs:
            config_path = self.config_dir / config_file
            if not config_path.exists():
                print(f"📥 下载配置文件: {config_file}")
                # 这里应该实现真实的下载逻辑
                # 为了示例，我们创建空文件
                config_path.touch()
            else:
                print(f"✅ 配置文件已存在: {config_file}")
    
    def config(self, args):
        """配置设置"""
        if args.platforms:
            self._configure_platforms(args.platforms)
        
        if args.filters:
            self._configure_filters(args.filters)
        
        if args.show:
            self._show_config()
    
    def _configure_platforms(self, platforms_str):
        """配置监控平台"""
        platforms = [p.strip() for p in platforms_str.split(',')]
        
        config_path = self.config_dir / "platforms.yaml"
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
        except:
            config = {"platforms": {}}
        
        # 更新平台配置
        all_platforms = {}
        
        for category_data in config.get('platforms', {}).values():
            all_platforms.update({p['name']: p for p in category_data})
        
        for platform in platforms:
            if platform in all_platforms:
                all_platforms[platform]['enabled'] = True
                print(f"✅ 启用平台: {platform}")
            else:
                print(f"❌ 不支持的平台: {platform}")
        
        # 保存配置
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, allow_unicode=True)
        
        print(f"📝 平台配置已更新: {', '.join(platforms)}")
    
    def _configure_filters(self, filters_str):
        """配置关键词过滤"""
        keywords = [k.strip() for k in filters_str.split(',')]
        
        config_path = self.config_dir / "filters.yaml"
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
        except:
            config = {"keywords": {"default_groups": []}}
        
        # 添加关键词组
        new_group = {
            "name": f"自定义组_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "keywords": keywords,
            "priority": 1,
            "enabled": True
        }
        
        config['keywords']['default_groups'].append(new_group)
        
        # 保存配置
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, allow_unicode=True)
        
        print(f"📝 关键词过滤已配置: {', '.join(keywords)}")
    
    def _show_config(self):
        """显示当前配置"""
        print("📋 当前配置:")
        
        # 显示平台配置
        try:
            with open(self.config_dir / "platforms.yaml", 'r') as f:
                platform_config = yaml.safe_load(f)
                
            print("\n📱 平台配置:")
            for category, platforms in platform_config.get('platforms', {}).items():
                enabled_platforms = [p['name'] for p in platforms if p.get('enabled', False)]
                print(f"  {category}: {', '.join(enabled_platforms) if enabled_platforms else '无'}")
        except:
            print("❌ 平台配置文件不存在")
        
        # 显示推送配置
        try:
            with open(self.config_dir / "push_settings.yaml", 'r') as f:
                push_config = yaml.safe_load(f)
                
            print("\n📤 推送配置:")
            for channel, config in push_config.get('channels', {}).items():
                status = "✅ 启用" if config.get('enabled', False) else "❌ 禁用"
                print(f"  {channel}: {status}")
        except:
            print("❌ 推送配置文件不存在")
    
    async def start(self, args):
        """启动监控"""
        mode = args.mode
        hours = args.hours
        
        print(f"🔥 启动 TrendRadar 监控 (模式: {mode})")
        
        # 初始化组件
        self.aggregator = TrendAggregator()
        self.analyzer = TrendAnalyzer()
        self.pusher = SmartPushSystem()
        
        try:
            if mode == "current":
                await self._run_current_mode(hours)
            elif mode == "daily":
                await self._run_daily_mode(hours)
            elif mode == "incremental":
                await self._run_incremental_mode(hours)
            else:
                print(f"❌ 不支持的模式: {mode}")
                
        except KeyboardInterrupt:
            print("\n⏹️  监控已停止")
        finally:
            if self.aggregator:
                await self.aggregator.close()
            if self.pusher:
                await self.pusher.close()
    
    async def _run_current_mode(self, hours):
        """运行当前榜单模式"""
        print("📊 当前榜单模式 - 每30分钟推送")
        
        while True:
            try:
                print(f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 开始数据采集...")
                
                # 采集数据
                items = await self.aggregator.fetch_all_platforms()
                self.aggregator.save_items(items)
                
                # 获取高评分热点
                top_items = items[:10]
                
                # 推送热点
                if top_items:
                    await self.pusher.send_hot_items([item.to_dict() for item in top_items], mode="current")
                    print(f"✅ 推送了 {len(top_items)} 条热点")
                else:
                    print("ℹ️  暂无热点数据")
                
                # 等待30分钟
                await asyncio.sleep(30 * 60)
                
            except Exception as e:
                print(f"❌ 运行异常: {e}")
                await asyncio.sleep(5 * 60)  # 出错后等待5分钟
    
    async def _run_daily_mode(self, hours):
        """运行当日汇总模式"""
        print("📋 当日汇总模式 - 每4小时推送汇总")
        
        while True:
            try:
                print(f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 生成日报...")
                
                # 获取最近4小时数据
                recent_items = self.aggregator.get_recent_items(hours=4, limit=50)
                
                if recent_items:
                    # 发送汇总
                    await self.pusher.send_hot_items([item.to_dict() for item in recent_items], mode="daily")
                    
                    # 生成并发送分析报告
                    analysis_results = {
                        'platform_stats': self.aggregator.get_platform_stats(hours=4),
                        'top_keywords': self.analyzer.keyword_analysis(hours=4).results.get('keywords', [])[:10],
                        'sentiment_summary': self.analyzer.sentiment_analysis(hours=4).results.get('sentiment_distribution', {}),
                        'trend_summary': self.analyzer.trend_analysis(hours=4).results.get('metrics', {})
                    }
                    
                    await self.pusher.send_analysis_report(analysis_results)
                    print(f"✅ 发送了日报，包含 {len(recent_items)} 条热点")
                else:
                    print("ℹ️  暂无数据，跳过本次汇总")
                
                # 等待4小时
                await asyncio.sleep(4 * 60 * 60)
                
            except Exception as e:
                print(f"❌ 运行异常: {e}")
                await asyncio.sleep(30 * 60)
    
    async def _run_incremental_mode(self, hours):
        """运行增量监控模式"""
        print("🔄 增量监控模式 - 仅推送新变化")
        
        last_checkpoint = datetime.now()
        
        while True:
            try:
                print(f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 检查增量...")
                
                # 获取最近30分钟数据
                recent_items = self.aggregator.get_recent_items(hours=0.5, limit=100)
                
                if recent_items:
                    # 推送增量内容
                    await self.pusher.send_hot_items([item.to_dict() for item in recent_items], mode="incremental")
                    print(f"✅ 推送了 {len(recent_items)} 条增量热点")
                else:
                    print("ℹ️  无新增热点")
                
                # 等待30分钟
                await asyncio.sleep(30 * 60)
                
            except Exception as e:
                print(f"❌ 运行异常: {e}")
                await asyncio.sleep(10 * 60)
    
    async def query(self, args):
        """查询分析"""
        query_text = " ".join(args.query)
        
        print(f"🔍 执行查询: {query_text}")
        
        self.analyzer = TrendAnalyzer()
        
        try:
            result = self.analyzer.natural_language_query(query_text)
            
            print(f"\n📊 查询结果:")
            print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
            
        except Exception as e:
            print(f"❌ 查询失败: {e}")
    
    async def analyze(self, args):
        """执行分析"""
        analysis_types = args.types or ['trend']
        hours = args.hours or 24
        
        print(f"🔬 执行分析: {', '.join(analysis_types)} (最近{hours}小时)")
        
        self.analyzer = TrendAnalyzer()
        
        for analysis_type in analysis_types:
            try:
                print(f"\n📊 {analysis_type} 分析:")
                
                if analysis_type == 'trend':
                    result = self.analyzer.trend_analysis(hours)
                elif analysis_type == 'sentiment':
                    result = self.analyzer.sentiment_analysis(hours)
                elif analysis_type == 'keyword':
                    result = self.analyzer.keyword_analysis(hours)
                elif analysis_type == 'cross_platform':
                    result = self.analyzer.cross_platform_comparison(hours)
                elif analysis_type == 'summary':
                    result = self.analyzer.intelligent_summary(hours)
                else:
                    print(f"❌ 不支持的分析类型: {analysis_type}")
                    continue
                
                print(result.summary)
                print(f"📊 详细结果:")
                print(json.dumps(result.results, ensure_ascii=False, indent=2))
                
            except Exception as e:
                print(f"❌ {analysis_type} 分析失败: {e}")
    
    async def report(self, args):
        """生成报告"""
        format_type = args.format or 'html'
        output_path = args.output or f"reports/trend_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format_type}"
        
        print(f"📋 生成报告: {format_type} 格式")
        
        self.aggregator = TrendAggregator()
        self.analyzer = TrendAnalyzer()
        
        try:
            # 生成报告数据
            recent_items = self.aggregator.get_recent_items(hours=24, limit=100)
            analysis_results = {
                'platform_stats': self.aggregator.get_platform_stats(hours=24),
                'trend_analysis': self.analyzer.trend_analysis(hours=24),
                'sentiment_analysis': self.analyzer.sentiment_analysis(hours=24),
                'keyword_analysis': self.analyzer.keyword_analysis(hours=24)
            }
            
            # 生成报告文件
            if format_type == 'html':
                report_content = self._generate_html_report(recent_items, analysis_results)
            elif format_type == 'json':
                report_content = json.dumps({
                    'items': [item.to_dict() for item in recent_items],
                    'analysis': {k: v.to_dict() for k, v in analysis_results.items()}
                }, ensure_ascii=False, indent=2)
            else:
                report_content = "文本格式报告待实现"
            
            # 保存报告
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            print(f"✅ 报告已生成: {output_path}")
            
        except Exception as e:
            print(f"❌ 报告生成失败: {e}")
    
    def _generate_html_report(self, items, analysis_results):
        """生成HTML报告"""
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>TrendRadar 热点报告</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background: #f0f8ff; padding: 20px; border-radius: 8px; }
        .section { margin: 20px 0; }
        .item { margin: 10px 0; padding: 10px; border-left: 4px solid #007bff; }
        .stats { display: flex; gap: 20px; }
        .stat-box { flex: 1; background: #f8f9fa; padding: 15px; border-radius: 8px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔥 TrendRadar 热点报告</h1>
        <p>生成时间: {datetime}</p>
    </div>
    
    <div class="section">
        <h2>📊 基础统计</h2>
        <div class="stats">
            <div class="stat-box">
                <h3>热点统计</h3>
                <p>总量: {total_count}</p>
            </div>
        </div>
    </div>
    
    <div class="section">
        <h2>📈 热点榜单</h2>
        {hot_items_html}
    </div>
</body>
</html>
        """
        
        # 格式化热点项
        hot_items_html = ""
        for i, item in enumerate(items[:20], 1):
            hot_items_html += f'''
        <div class="item">
            <strong>{i}. {item.title}</strong><br>
            <small>平台: {item.platform} | 评分: {item.score}</small>
        </div>
            '''
        
        return html_template.format(
            datetime=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_count=len(items),
            hot_items_html=hot_items_html
        )

def main():
    """主函数"""
    cli = TrendAggregatorCLI()
    
    parser = argparse.ArgumentParser(description="TrendRadar CLI - 热点智能聚合器")
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 初始化命令
    init_parser = subparsers.add_parser('init', help='初始化技能')
    
    # 配置命令
    config_parser = subparsers.add_parser('config', help='配置设置')
    config_parser.add_argument('--platforms', help='配置监控平台 (逗号分隔)')
    config_parser.add_argument('--filters', help='配置关键词过滤 (逗号分隔)')
    config_parser.add_argument('--show', action='store_true', help='显示当前配置')
    
    # 启动命令
    start_parser = subparsers.add_parser('start', help='启动监控')
    start_parser.add_argument('--mode', choices=['current', 'daily', 'incremental'], 
                            default='current', help='监控模式')
    start_parser.add_argument('--hours', type=int, default=24, help='监控时长(小时)')
    
    # 查询命令
    query_parser = subparsers.add_parser('query', help='执行查询')
    query_parser.add_argument('query', nargs='*', help='查询内容')
    
    # 分析命令
    analyze_parser = subparsers.add_parser('analyze', help='执行分析')
    analyze_parser.add_argument('--types', nargs='+', 
                               choices=['trend', 'sentiment', 'keyword', 'cross_platform', 'summary'],
                               help='分析类型')
    analyze_parser.add_argument('--hours', type=int, help='分析时长(小时)')
    
    # 报告命令
    report_parser = subparsers.add_parser('report', help='生成报告')
    report_parser.add_argument('--format', choices=['html', 'json', 'txt'], default='html', help='报告格式')
    report_parser.add_argument('--output', help='输出路径')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 执行对应命令
    if args.command == 'init':
        cli.init()
    elif args.command == 'config':
        cli.config(args)
    else:
        # 异步命令
        asyncio.run(cli._execute_async_command(args))

async def async_main():
    """异步主函数"""
    pass

# 为CLI类添加异步执行方法
async def _execute_async_command(self, args):
    """执行异步命令"""
    if args.command == 'start':
        await self.start(args)
    elif args.command == 'query':
        await self.query(args)
    elif args.command == 'analyze':
        await self.analyze(args)
    elif args.command == 'report':
        await self.report(args)

# 动态添加方法
TrendAggregatorCLI._execute_async_command = _execute_async_command

if __name__ == "__main__":
    main()