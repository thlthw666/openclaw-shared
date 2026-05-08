#!/usr/bin/env python3
"""
决策仪表盘生成器
基于daily_stock_analysis的简洁输出格式
"""

from datetime import datetime
from typing import Dict, List
from trading_discipline import TradingDiscipline

class DashboardGenerator:
    """决策仪表盘生成器"""
    
    def __init__(self):
        self.discipline = TradingDiscipline()
    
    def generate_single_stock_dashboard(
        self,
        symbol: str,
        stock_name: str,
        analysis_data: Dict
    ) -> str:
        """
        生成单只股票的决策仪表盘
        
        Args:
            symbol: 股票代码
            stock_name: 股票名称
            analysis_data: {
                'current_price': 当前价,
                'ma5': 5日均线,
                'ma10': 10日均线,
                'ma20': 20日均线,
                'support': 支撑位,
                'resistance': 压力位,
                'volume_status': 成交量状态,
                'capital_flow': 资金流向,
                'technical_score': 技术面评分,
                'fundamental_score': 基本面评分,
                'sentiment_score': 情绪面评分,
                'risk_score': 风险评分,
                'one_sentence': 一句话结论,
                'risk_alerts': [风险点列表],
                'positive_catalysts': [利好催化列表],
                'latest_news': 最新消息
            }
        """
        # 提取数据
        current_price = analysis_data.get('current_price', 0)
        ma5 = analysis_data.get('ma5', 0)
        ma10 = analysis_data.get('ma10', 0)
        ma20 = analysis_data.get('ma20', 0)
        support = analysis_data.get('support', 0)
        resistance = analysis_data.get('resistance', 0)
        
        # 交易纪律检查
        dev_check = self.discipline.check_deviation_rate(current_price, ma20)
        trend_check = self.discipline.check_trend_alignment(ma5, ma10, ma20)
        
        # 计算止损和目标价
        stop_price, stop_exp = self.discipline.calculate_stop_loss(
            current_price, support
        )
        target_price, target_exp = self.discipline.calculate_target_price(
            current_price, resistance
        )
        
        # 计算综合评分
        score = self.discipline.calculate_comprehensive_score(
            analysis_data.get('technical_score', 50),
            analysis_data.get('fundamental_score', 50),
            analysis_data.get('sentiment_score', 50),
            analysis_data.get('risk_score', 50),
            trend_check,
            dev_check
        )
        
        # 获取评级
        rating, emoji, advice = self.discipline.get_rating_by_score(score)
        
        # 生成检查清单
        checklist = self.discipline.generate_checklist(
            trend_check,
            dev_check,
            analysis_data.get('volume_status', '待数据'),
            analysis_data.get('capital_flow', '待数据')
        )
        
        # 格式化风险警报
        risk_alerts = analysis_data.get('risk_alerts', [])
        risk_section = ""
        if risk_alerts:
            risk_section = "🚨 风险警报:\n"
            for i, alert in enumerate(risk_alerts, 1):
                risk_section += f"  风险点{i}：{alert}\n"
        
        # 格式化利好催化
        catalysts = analysis_data.get('positive_catalysts', [])
        catalyst_section = ""
        if catalysts:
            catalyst_section = "✨ 利好催化:\n"
            for i, cat in enumerate(catalysts, 1):
                catalyst_section += f"  利好{i}：{cat}\n"
        
        # 生成仪表盘
        dashboard = f"""
{emoji} **{stock_name} ({symbol})**

📊 **综合评分**: {score}/100 | **评级**: {rating} | **趋势**: {trend_check['alignment']}

💡 **一句话结论**:
{analysis_data.get('one_sentence', '等待分析完成')}

📍 **关键点位**:
- 当前价: ¥{current_price:.2f}
- 买入价: ¥{support:.2f} (条件: 回调至支撑位)
- {stop_exp}
- {target_exp}

{checklist}

{risk_section}
{catalyst_section}
📢 **最新动态**: {analysis_data.get('latest_news', '暂无重要消息')}

---
"""
        return dashboard
    
    def generate_multi_stock_summary(
        self,
        stocks_data: List[Dict]
    ) -> str:
        """
        生成多只股票的汇总仪表盘
        
        Args:
            stocks_data: [{
                'symbol': 股票代码,
                'name': 股票名称,
                'score': 综合评分,
                'rating': 评级,
                'emoji': 颜色标记
            }, ...]
        """
        date_str = datetime.now().strftime('%Y-%m-%d')
        
        # 统计评级分布
        buy_count = sum(1 for s in stocks_data if '买入' in s['rating'])
        hold_count = sum(1 for s in stocks_data if '观望' in s['rating'] or '增持' in s['rating'])
        sell_count = sum(1 for s in stocks_data if '卖出' in s['rating'] or '减持' in s['rating'])
        
        summary = f"""
🎯 **{date_str} 决策仪表盘**

共分析 {len(stocks_data)} 只股票 | 🟢买入:{buy_count} 🟡观望:{hold_count} 🔴卖出:{sell_count}

📊 **分析结果摘要**
"""
        
        # 添加每只股票的简要信息
        for stock in stocks_data:
            summary += f"{stock['emoji']} {stock['name']}({stock['symbol']}): {stock['rating']} | 评分 {stock['score']} | {stock.get('trend', '待分析')}\n"
        
        return summary

# 使用示例
if __name__ == "__main__":
    generator = DashboardGenerator()
    
    # 模拟数据
    test_data = {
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
            '近期乖离率偏高，存在短期回调风险',
            '成交量虽放大但换手率较低，需要持续确认'
        ],
        'positive_catalysts': [
            '基本面稳健，ROE保持30%以上',
            '技术面均线多头排列，趋势向上',
            '行业龙头地位稳固，护城河深厚'
        ],
        'latest_news': '公司公告Q4营收超预期，净利润同比增长15%'
    }
    
    print("=" * 70)
    print("决策仪表盘测试")
    print("=" * 70)
    
    dashboard = generator.generate_single_stock_dashboard(
        '600519.SH',
        '贵州茅台',
        test_data
    )
    
    print(dashboard)
    
    # 测试多股汇总
    print("\n" + "=" * 70)
    print("多股汇总测试")
    print("=" * 70)
    
    multi_stocks = [
        {'symbol': '600519.SH', 'name': '贵州茅台', 'score': 78, 'rating': '增持', 'emoji': '🟡', 'trend': '看多'},
        {'symbol': '000001.SZ', 'name': '平安银行', 'score': 65, 'rating': '观望', 'emoji': '⚪', 'trend': '震荡'},
        {'symbol': '300750.SZ', 'name': '宁德时代', 'score': 45, 'rating': '减持', 'emoji': '🟠', 'trend': '看空'}
    ]
    
    summary = generator.generate_multi_stock_summary(multi_stocks)
    print(summary)
