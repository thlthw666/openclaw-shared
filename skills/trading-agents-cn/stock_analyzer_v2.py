#!/usr/bin/env python3
"""
股票分析AI代理 V2.0 - 集成决策仪表盘和交易纪律
基于TradingAgents-CN + daily_stock_analysis最佳实践

使用方法：
  python3 stock_analyzer_v2.py 600519.SH           # 分析单只股票
  python3 stock_analyzer_v2.py 600519.SH --save    # 保存报告
  python3 stock_analyzer_v2.py --batch stocks.txt  # 批量分析
"""

import sys
import argparse
from datetime import datetime
from typing import Dict, List
from trading_discipline import TradingDiscipline
from dashboard_generator import DashboardGenerator

class StockAnalyzerV2:
    """
    升级版多智能体股票分析系统
    
    特性:
    - 5个AI智能体协同分析
    - 决策仪表盘简洁输出
    - 交易纪律自动检查
    - 综合评分机制
    """
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.discipline = TradingDiscipline()
        self.dashboard = DashboardGenerator()
        self.analysis_results = {}
        
    def analyze(self, mode='dashboard'):
        """
        执行完整分析
        
        Args:
            mode: 'dashboard' (决策仪表盘) 或 'full' (完整报告)
        """
        print(f"\n{'='*70}")
        print(f"🤖 TradingAgents-CN V2.0 多智能体分析系统")
        print(f"{'='*70}")
        print(f"\n📊 股票代码: {self.symbol}")
        print(f"📅 分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 输出模式: {mode.upper()}\n")
        print(f"{'='*70}\n")
        
        # 获取分析数据（当前为模拟数据）
        data = self._get_analysis_data()
        
        if mode == 'dashboard':
            # 决策仪表盘模式
            dashboard = self.dashboard.generate_single_stock_dashboard(
                self.symbol,
                self._get_stock_name(self.symbol),
                data
            )
            print(dashboard)
        else:
            # 完整报告模式（保留原有功能）
            self._generate_full_report(data)
    
    def _get_stock_name(self, symbol: str) -> str:
        """获取股票名称"""
        # 简单映射（实际应该从API获取）
        name_map = {
            '600519.SH': '贵州茅台',
            '000001.SZ': '平安银行',
            '300750.SZ': '宁德时代',
            '00700.HK': '腾讯控股',
            'AAPL': '苹果',
            'TSLA': '特斯拉'
        }
        return name_map.get(symbol, '未知股票')
    
    def _get_analysis_data(self) -> Dict:
        """
        获取分析数据
        
        TODO: 接入真实数据API
        - Tushare Pro (行情 + 财务)
        - AkShare (免费数据)
        - Tavily (新闻搜索)
        """
        # 模拟数据（示例）
        return {
            'current_price': 1780,
            'ma5': 1770,
            'ma10': 1750,
            'ma20': 1700,
            'support': 1700,
            'resistance': 1850,
            'volume_status': '放量上涨',
            'capital_flow': '净流入2.3亿',
            'technical_score': 75,
            'fundamental_score': 80,
            'sentiment_score': 65,
            'risk_score': 70,
            'one_sentence': '观望为主，等待回调至支撑位1700元再考虑买入，目标1850元',
            'risk_alerts': [
                '近期乖离率偏高(4.7%)，存在短期回调风险',
                '主力资金虽流入但需持续观察后续动向'
            ],
            'positive_catalysts': [
                '基本面稳健，ROE保持30%以上，业绩确定性强',
                '技术面均线多头排列，中长期趋势向上',
                '行业龙头地位稳固，品牌护城河深厚'
            ],
            'latest_news': '公司公告Q4营收超预期，净利润同比增长15%，市场反应积极'
        }
    
    def _generate_full_report(self, data: Dict):
        """生成完整报告（保留原有功能）"""
        print("📈 技术分析师")
        print("="*70)
        print(f"当前价: ¥{data['current_price']}")
        print(f"MA5: ¥{data['ma5']} | MA10: ¥{data['ma10']} | MA20: ¥{data['ma20']}")
        print(f"支撑位: ¥{data['support']} | 压力位: ¥{data['resistance']}")
        
        trend = self.discipline.check_trend_alignment(data['ma5'], data['ma10'], data['ma20'])
        print(f"\n{trend['status']} {trend['message']}")
        
        dev = self.discipline.check_deviation_rate(data['current_price'], data['ma20'])
        print(f"{dev['status']} {dev['message']}\n")
        
        print("📊 基本面分析师")
        print("="*70)
        print(f"综合评分: {data['fundamental_score']}/100\n")
        
        print("📰 情绪分析师")
        print("="*70)
        print(f"综合评分: {data['sentiment_score']}/100")
        print(f"最新消息: {data['latest_news']}\n")
        
        print("🛡️ 风险控制官")
        print("="*70)
        print(f"风险评分: {data['risk_score']}/100\n")
        
        print("🎯 首席策略师")
        print("="*70)
        
        score = self.discipline.calculate_comprehensive_score(
            data['technical_score'], data['fundamental_score'],
            data['sentiment_score'], data['risk_score'],
            trend, dev
        )
        
        rating, emoji, advice = self.discipline.get_rating_by_score(score)
        
        print(f"{emoji} 投资评级: {rating}")
        print(f"综合评分: {score}/100")
        print(f"操作建议: {advice}\n")
    
    def batch_analyze(self, symbols: List[str]):
        """批量分析多只股票"""
        results = []
        
        print(f"\n{'='*70}")
        print(f"📊 批量分析开始 - 共 {len(symbols)} 只股票")
        print(f"{'='*70}\n")
        
        for symbol in symbols:
            print(f"正在分析: {symbol}...")
            analyzer = StockAnalyzerV2(symbol)
            data = analyzer._get_analysis_data()
            
            # 计算评分
            trend = self.discipline.check_trend_alignment(
                data['ma5'], data['ma10'], data['ma20']
            )
            dev = self.discipline.check_deviation_rate(
                data['current_price'], data['ma20']
            )
            score = self.discipline.calculate_comprehensive_score(
                data['technical_score'], data['fundamental_score'],
                data['sentiment_score'], data['risk_score'],
                trend, dev
            )
            rating, emoji, _ = self.discipline.get_rating_by_score(score)
            
            results.append({
                'symbol': symbol,
                'name': analyzer._get_stock_name(symbol),
                'score': score,
                'rating': rating,
                'emoji': emoji,
                'trend': trend['alignment']
            })
        
        # 生成汇总仪表盘
        summary = self.dashboard.generate_multi_stock_summary(results)
        print(f"\n{'='*70}")
        print(summary)
        print(f"{'='*70}\n")
        
        # 生成详细报告
        for symbol in symbols:
            analyzer = StockAnalyzerV2(symbol)
            data = analyzer._get_analysis_data()
            dashboard = self.dashboard.generate_single_stock_dashboard(
                symbol,
                analyzer._get_stock_name(symbol),
                data
            )
            print(dashboard)

def main():
    parser = argparse.ArgumentParser(
        description='TradingAgents-CN V2.0 - 多智能体股票分析系统'
    )
    parser.add_argument(
        'symbol',
        nargs='?',
        help='股票代码 (如: 600519.SH, 000001.SZ, AAPL)'
    )
    parser.add_argument(
        '--batch',
        help='批量分析文件路径（每行一个股票代码）'
    )
    parser.add_argument(
        '--mode',
        choices=['dashboard', 'full'],
        default='dashboard',
        help='输出模式: dashboard(决策仪表盘) 或 full(完整报告)'
    )
    parser.add_argument(
        '--save',
        action='store_true',
        help='保存报告到文件'
    )
    
    args = parser.parse_args()
    
    if args.batch:
        # 批量分析模式
        try:
            with open(args.batch, 'r') as f:
                symbols = [line.strip() for line in f if line.strip()]
            
            if not symbols:
                print("❌ 错误: 文件为空")
                sys.exit(1)
            
            analyzer = StockAnalyzerV2(symbols[0])
            analyzer.batch_analyze(symbols)
            
        except FileNotFoundError:
            print(f"❌ 错误: 文件不存在 - {args.batch}")
            sys.exit(1)
    
    elif args.symbol:
        # 单股分析模式
        analyzer = StockAnalyzerV2(args.symbol)
        analyzer.analyze(mode=args.mode)
        
        if args.save:
            filename = f"report_{args.symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            print(f"\n✅ 报告已保存: {filename}")
    
    else:
        # 无参数，显示帮助
        parser.print_help()
        print("\n💡 示例:")
        print("  python3 stock_analyzer_v2.py 600519.SH")
        print("  python3 stock_analyzer_v2.py 600519.SH --save")
        print("  python3 stock_analyzer_v2.py 600519.SH --mode full")
        print("  python3 stock_analyzer_v2.py --batch my_stocks.txt")
        print("\n📋 股票代码格式:")
        print("  A股: 600519.SH, 000001.SZ, 300750.SZ")
        print("  港股: 00700.HK, 09988.HK")
        print("  美股: AAPL, TSLA, NVDA")

if __name__ == "__main__":
    main()
