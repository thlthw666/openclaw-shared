#!/usr/bin/env python3
"""
A股实时股票数据分析工具
支持多种数据源接入
"""

import requests
import json
import pandas as pd
import time
from datetime import datetime, timedelta
import sys

class StockDataAnalyzer:
    def __init__(self):
        self.sources = {
            '新浪': 'sina',
            '东方财富': 'eastmoney', 
            '腾讯': 'tencent',
            '新浪实时': 'sina_realtime'
        }
        
    def get_sina_realtime_data(self, stock_codes):
        """获取新浪实时行情数据"""
        if isinstance(stock_codes, str):
            stock_codes = [stock_codes]
            
        # 格式化股票代码
        formatted_codes = []
        for code in stock_codes:
            if code.startswith('60'):
                formatted_codes.append(f"sh{code}")
            elif code.startswith('00') or code.startswith('30'):
                formatted_codes.append(f"sz{code}")
            else:
                formatted_codes.append(code)
        
        url = f"http://hq.sinajs.cn/list={','.join(formatted_codes)}"
        
        try:
            response = requests.get(url, timeout=10)
            response.encoding = 'gbk'
            
            data = []
            lines = response.text.strip().split('\n')
            
            for line in lines:
                if '=' in line:
                    parts = line.split('=')
                    if len(parts) == 2:
                        code = parts[0].split('_')[-1]
                        values = parts[1].strip('"').split(',')
                        
                        if len(values) > 30:  # 完整数据
                            stock_info = {
                                'code': code,
                                'name': values[0],
                                'open': float(values[1]) if values[1] else 0,
                                'yesterday_close': float(values[2]) if values[2] else 0,
                                'current': float(values[3]) if values[3] else 0,
                                'high': float(values[4]) if values[4] else 0,
                                'low': float(values[5]) if values[5] else 0,
                                'volume': int(values[8]) if values[8] else 0,
                                'amount': float(values[9]) if values[9] else 0,
                                'time': values[30] if len(values) > 30 else '',
                                'change': 0,
                                'change_percent': 0
                            }
                            
                            # 计算涨跌幅
                            if stock_info['yesterday_close'] > 0:
                                stock_info['change'] = stock_info['current'] - stock_info['yesterday_close']
                                stock_info['change_percent'] = (stock_info['change'] / stock_info['yesterday_close']) * 100
                            
                            data.append(stock_info)
            
            return data
            
        except Exception as e:
            print(f"获取新浪数据失败: {e}")
            return []
    
    def get_eastmoney_data(self, stock_codes):
        """获取东方财富数据"""
        if isinstance(stock_codes, str):
            stock_codes = [stock_codes]
        
        results = []
        
        for code in stock_codes:
            market = "1" if code.startswith('60') else "0"
            url = f"http://push2.eastmoney.com/api/qt/stock/get?secid={market}.{code}&fields=f43,f44,f45,f46,f47,f48,f49,f50,f51,f52,f53,f54,f55,f56,f57,f58"
            
            try:
                response = requests.get(url, timeout=10)
                data = response.json()
                
                if data.get('data') and data['data'].get('f43'):
                    stock_data = data['data']
                    results.append({
                        'code': code,
                        'name': stock_data.get('f58', ''),
                        'current': stock_data.get('f43', 0) / 100,  # 价格需要除以100
                        'yesterday_close': stock_data.get('f60', 0) / 100,
                        'open': stock_data.get('f46', 0) / 100,
                        'high': stock_data.get('f44', 0) / 100,
                        'low': stock_data.get('f45', 0) / 100,
                        'volume': stock_data.get('f47', 0),
                        'amount': stock_data.get('f48', 0),
                        'change': stock_data.get('f170', 0) / 100,
                        'change_percent': stock_data.get('f171', 0) / 100
                    })
                    
            except Exception as e:
                print(f"获取东方财富数据失败 {code}: {e}")
        
        return results
    
    def get_tencent_data(self, stock_codes):
        """获取腾讯证券数据"""
        if isinstance(stock_codes, str):
            stock_codes = [stock_codes]
        
        results = []
        
        for code in stock_codes:
            market = "sh" if code.startswith('60') else "sz"
            url = f"http://qt.gtimg.cn/q={market}{code}"
            
            try:
                response = requests.get(url, timeout=10)
                response.encoding = 'gbk'
                
                if '~' in response.text:
                    data_str = response.text.split('v_')[1].split('~')
                    if len(data_str) > 30:
                        results.append({
                            'code': code,
                            'name': data_str[1],
                            'current': float(data_str[3]) if data_str[3] else 0,
                            'yesterday_close': float(data_str[4]) if data_str[4] else 0,
                            'open': float(data_str[5]) if data_str[5] else 0,
                            'volume': int(data_str[6]) if data_str[6] else 0,
                            'high': float(data_str[33]) if len(data_str) > 33 else 0,
                            'low': float(data_str[34]) if len(data_str) > 34 else 0
                        })
                        
            except Exception as e:
                print(f"获取腾讯数据失败 {code}: {e}")
        
        return results
    
    def format_output(self, data, source="数据源"):
        """格式化输出数据"""
        if not data:
            print(f"❌ 无数据")
            return
        
        print(f"\n📊 {source} - {len(data)} 支股票数据")
        print("=" * 80)
        print(f"{'股票代码':<10}{'股票名称':<12}{'最新价':<10}{'涨跌':<8}{'涨跌幅':<10}{'成交量':<12}{'更新时间'}")
        print("-" * 80)
        
        for stock in data:
            change_symbol = "📈" if stock.get('change', 0) >= 0 else "📉"
            print(f"{stock['code']:<10}{stock['name']:<12}"
                  f"{stock['current']:<10.2f}{change_symbol}{stock.get('change', 0):<7.2f}"
                  f"{stock.get('change_percent', 0):<9.2f}%{stock.get('volume', 0):<12,}"
                  f"{stock.get('time', '')}")
        
        print("=" * 80)
    
    def analyze_stocks(self, stock_codes, source='sina'):
        """分析股票数据"""
        print(f"\n🔍 正在获取股票数据...")
        
        if source == 'sina':
            data = self.get_sina_realtime_data(stock_codes)
        elif source == 'eastmoney':
            data = self.get_eastmoney_data(stock_codes)
        elif source == 'tencent':
            data = self.get_tencent_data(stock_codes)
        else:
            data = self.get_sina_realtime_data(stock_codes)
        
        # 格式化输出
        self.format_output(data, f"{source.upper()}实时行情")
        
        # 简单分析
        if data:
            self.quick_analysis(data)
        
        return data
    
    def quick_analysis(self, data):
        """快速分析"""
        positive = len([s for s in data if s.get('change', 0) > 0])
        negative = len([s for s in data if s.get('change', 0) < 0])
        flat = len(data) - positive - negative
        
        avg_change = sum(s.get('change_percent', 0) for s in data) / len(data) if data else 0
        
        print(f"\n📈 快速分析:")
        print(f"🟢 上涨: {positive} 支 | 📉 下跌: {negative} 支 | ➡️ 平盘: {flat} 支")
        print(f"📊 平均涨跌幅: {avg_change:.2f}%")
        
        # 涨幅榜
        top_gainers = sorted([s for s in data if s.get('change_percent', 0) > 0], 
                           key=lambda x: x.get('change_percent', 0), reverse=True)[:3]
        
        if top_gainers:
            print(f"\n🏆 涨幅榜前3:")
            for i, stock in enumerate(top_gainers, 1):
                print(f"  {i}. {stock['name']} ({stock['code']}): +{stock.get('change_percent', 0):.2f}%")
        
        # 跌幅榜
        top_losers = sorted([s for s in data if s.get('change_percent', 0) < 0], 
                           key=lambda x: x.get('change_percent', 0))[:3]
        
        if top_losers:
            print(f"\n📉 跌幅榜前3:")
            for i, stock in enumerate(top_losers, 1):
                print(f"  {i}. {stock['name']} ({stock['code']}): {stock.get('change_percent', 0):.2f}%")
    
    def watch_stocks(self, stock_codes, interval=30, max_times=10):
        """监控股票 - 每30秒更新一次"""
        print(f"🔄 开始监控股票 {' '.join(stock_codes)}...")
        print(f"⏰ 更新间隔: {interval}秒 | 最大监控次数: {max_times}")
        print("按 Ctrl+C 停止监控\n")
        
        count = 0
        while count < max_times:
            try:
                print(f"\n⏰ 第 {count + 1} 次更新 - {datetime.now().strftime('%H:%M:%S')}")
                self.analyze_stocks(stock_codes)
                
                count += 1
                if count < max_times:
                    time.sleep(interval)
                    
            except KeyboardInterrupt:
                print("\n🛑 监控已停止")
                break
            except Exception as e:
                print(f"❌ 监控出错: {e}")
                time.sleep(interval)

def main():
    """主函数"""
    analyzer = StockDataAnalyzer()
    
    # 热门股票代码
    popular_stocks = [
        '000001',  # 平安银行
        '000002',  # 万科A  
        '600519',  # 贵州茅台
        '600036',  # 招商银行
        '000858',  # 五粮液
        '002415',  # 海康威视
        '300750',  # 宁德时代
    ]
    
    if len(sys.argv) > 1:
        if sys.argv[1] == 'watch':
            # 监控模式
            stock_codes = sys.argv[2:3] or popular_stocks[:3]
            interval = int(sys.argv[3]) if len(sys.argv) > 3 else 30
            analyzer.watch_stocks(stock_codes, interval)
        elif sys.argv[1] == 'help':
            print("使用方法:")
            print("python stock-tools.py [股票代码...]           # 获取实时行情")
            print("python stock-tools.py watch [股票代码] [间隔]  # 监控模式")
            print("python stock-tools.py help                   # 显示帮助")
            print("\n示例:")
            print("python stock-tools.py 000001 600519")
            print("python stock-tools.py watch 000001 600519 60")
        else:
            # 获取指定股票行情
            analyzer.analyze_stocks(sys.argv[1:])
    else:
        # 默认显示热门股票
        print("🔥 热门股票实时行情:")
        analyzer.analyze_stocks(popular_stocks)

if __name__ == "__main__":
    main()