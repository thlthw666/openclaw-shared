#!/usr/bin/env python3
"""
股票分析核心模块
提供实时行情、技术分析、基本面分析等功能
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class StockAnalyzer:
    """股票分析器主类"""
    
    def __init__(self, stock_code, market='A'):
        """
        初始化股票分析器
        
        Args:
            stock_code: 股票代码
            market: 市场类型 (A: A股, H: 港股, US: 美股)
        """
        self.stock_code = stock_code
        self.market = market
        self.symbol = self._format_symbol()
        self.stock = None
        self.historical_data = None
        
    def _format_symbol(self):
        """根据市场类型格式化股票代码"""
        if self.market == 'A':
            if self.stock_code.startswith('6'):
                return f"{self.stock_code}.SS"  # 沪市
            elif self.stock_code.startswith('0') or self.stock_code.startswith('3'):
                return f"{self.stock_code}.SZ"  # 深市/创业板
            else:
                return f"{self.stock_code}.SS"
        elif self.market == 'H':
            return f"{self.stock_code}.HK"
        elif self.market == 'US':
            return self.stock_code
        else:
            return self.stock_code
    
    def fetch_data(self, period='1mo', interval='1d'):
        """
        获取股票历史数据
        
        Args:
            period: 时间周期 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)
            interval: 时间间隔 (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1d, 5d, 1wk, 1mo, 3mo)
        """
        try:
            self.stock = yf.Ticker(self.symbol)
            self.historical_data = self.stock.history(period=period, interval=interval)
            
            if self.historical_data.empty:
                raise ValueError(f"无法获取股票数据: {self.stock_code}")
                
            print(f"✅ 成功获取 {self.stock_code} 数据: {len(self.historical_data)} 条记录")
            return self.historical_data
        except Exception as e:
            print(f"❌ 获取数据失败: {e}")
            return None
    
    def get_basic_info(self):
        """获取股票基本信息"""
        if not self.stock:
            self.fetch_data()
        
        info = {
            '股票代码': self.stock_code,
            '市场类型': self.market,
            '雅虎金融代号': self.symbol,
            '公司名称': '未知',
            '当前价格': 'N/A',
            '涨跌幅': 'N/A',
            '市值': 'N/A',
            '市盈率': 'N/A',
            '市净率': 'N/A',
            '股息率': 'N/A'
        }
        
        try:
            info_dict = self.stock.info
            info.update({
                '公司名称': info_dict.get('longName', '未知'),
                '当前价格': f"{info_dict.get('currentPrice', info_dict.get('regularMarketPrice', 'N/A')):.2f}",
                '涨跌幅': f"{info_dict.get('regularMarketChangePercent', 'N/A'):.2f}%" if info_dict.get('regularMarketChangePercent') else 'N/A',
                '市值': f"{info_dict.get('marketCap', 'N/A'):,.0f}" if info_dict.get('marketCap') else 'N/A',
                '市盈率': f"{info_dict.get('trailingPE', 'N/A'):.2f}",
                '市净率': f"{info_dict.get('priceToBook', 'N/A'):.2f}",
                '股息率': f"{info_dict.get('dividendYield', 'N/A'):.2f}%"
            })
        except:
            pass
            
        return info
    
    def calculate_technical_indicators(self):
        """计算技术指标"""
        if self.historical_data is None or self.historical_data.empty:
            self.fetch_data()
        
        df = self.historical_data.copy()
        
        # 移动平均线
        df['MA5'] = df['Close'].rolling(window=5).mean()
        df['MA10'] = df['Close'].rolling(window=10).mean()
        df['MA20'] = df['Close'].rolling(window=20).mean()
        df['MA60'] = df['Close'].rolling(window=60).mean()
        
        # RSI (相对强弱指数)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = df['Close'].ewm(span=12, adjust=False).mean()
        exp2 = df['Close'].ewm(span=26, adjust=False).mean()
        df['MACD'] = exp1 - exp2
        df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        df['Histogram'] = df['MACD'] - df['Signal']
        
        # 布林带
        df['BB_middle'] = df['Close'].rolling(window=20).mean()
        bb_std = df['Close'].rolling(window=20).std()
        df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
        df['BB_lower'] = df['BB_middle'] - (bb_std * 2)
        
        # 成交量分析
        df['Volume_MA20'] = df['Volume'].rolling(window=20).mean()
        
        return df
    
    def analyze_trend(self):
        """趋势分析"""
        if self.historical_data is None or self.historical_data.empty:
            self.fetch_data()
        
        df = self.historical_data
        current_price = df['Close'].iloc[-1]
        
        # 支撑位和阻力位
        recent_high = df['High'].tail(20).max()
        recent_low = df['Low'].tail(20).min()
        
        # 简单趋势判断
        price_change_5d = (current_price - df['Close'].iloc[-6]) / df['Close'].iloc[-6] * 100
        volume_change = (df['Volume'].iloc[-1] - df['Volume'].iloc[-6]) / df['Volume'].iloc[-6] * 100
        
        trend_analysis = {
            '当前价格': f"{current_price:.2f}",
            '近期高点': f"{recent_high:.2f}",
            '近期低点': f"{recent_low:.2f}",
            '5日涨跌幅': f"{price_change_5d:.2f}%",
            '成交量变化': f"{volume_change:.2f}%",
            '趋势判断': '',
            '支撑位': f"{recent_low:.2f}",
            '阻力位': f"{recent_high:.2f}"
        }
        
        # 简单趋势判断逻辑
        if price_change_5d > 5:
            trend_analysis['趋势判断'] = '强劲上涨'
        elif price_change_5d > 0:
            trend_analysis['趋势判断'] = '缓慢上涨'
        elif price_change_5d < -5:
            trend_analysis['趋势判断'] = '大幅下跌'
        elif price_change_5d < 0:
            trend_analysis['趋势判断'] = '缓慢下跌'
        else:
            trend_analysis['趋势判断'] = '横盘整理'
            
        return trend_analysis
    
    def risk_assessment(self):
        """风险评估"""
        if self.historical_data is None or self.historical_data.empty:
            self.fetch_data(period='3mo')
        
        df = self.historical_data
        
        # 波动率计算
        returns = df['Close'].pct_change()
        volatility = returns.std() * np.sqrt(252)  # 年化波动率
        
        # 最大回撤
        cum_returns = (1 + returns).cumprod()
        running_max = cum_returns.cummax()
        drawdown = (cum_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # 夏普比率（简化版）
        risk_free_rate = 0.03  # 假设无风险利率3%
        excess_returns = returns.mean() * 252 - risk_free_rate
        sharpe_ratio = excess_returns / volatility if volatility != 0 else 0
        
        risk_levels = {
            '低风险': volatility < 0.2,
            '中等风险': 0.2 <= volatility < 0.4,
            '高风险': volatility >= 0.4
        }
        
        risk_level = next((level for level, condition in risk_levels.items() if condition), '极高风险')
        
        return {
            '年化波动率': f"{volatility:.2%}",
            '最大回撤': f"{max_drawdown:.2%}",
            '夏普比率': f"{sharpe_ratio:.2f}",
            '风险等级': risk_level,
            '建议仓位': '重仓' if volatility < 0.2 else '中等仓位' if volatility < 0.4 else '轻仓'
        }
    
    def generate_report(self, report_type='basic'):
        """生成分析报告"""
        basic_info = self.get_basic_info()
        trend_analysis = self.analyze_trend()
        risk_assessment = self.risk_assessment()
        
        report = f"""
=======================================
        📊 股票分析报告
=======================================

一、股票基本信息
--------------------------------------
"""
        for key, value in basic_info.items():
            report += f"{key}: {value}\n"
        
        report += f"""
二、技术分析与趋势
--------------------------------------"""
        for key, value in trend_analysis.items():
            report += f"{key}: {value}\n"
        
        report += f"""
三、风险评估
--------------------------------------"""
        for key, value in risk_assessment.items():
            report += f"{key}: {value}\n"
        
        report += f"""
四、投资建议
--------------------------------------
基于当前分析，建议操作：

1. 短期操作（1-2周）:
   - {'可考虑买入' if float(trend_analysis['5日涨跌幅'][:-1]) < -2 else '观望为主'}
   - 止损位: {float(trend_analysis['支撑位']):.2f}

2. 中期策略（1-3个月）:
   - {risk_assessment['建议仓位']}配置
   - 关注阻力位: {float(trend_analysis['阻力位']):.2f}

3. 风险控制建议:
   - 仓位控制: {risk_assessment['建议仓位']}
   - 止损设置: 建议设置在支撑位下方3-5%

=======================================
报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
免责声明: 以上分析仅供参考，不构成投资建议
=======================================
"""
        return report

def analyze_stock(stock_code, market='A'):
    """简化版分析函数"""
    analyzer = StockAnalyzer(stock_code, market)
    return analyzer.generate_report()

if __name__ == "__main__":
    # 测试代码
    print("🔍 股票分析系统测试...")
    analyzer = StockAnalyzer("000001", "A")  # 平安银行
    report = analyzer.generate_report()
    print(report)