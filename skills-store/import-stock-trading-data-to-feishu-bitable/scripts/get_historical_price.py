#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取股票历史收盘价

使用新浪财经API获取指定日期的股票收盘价
适用于估算历史卖出记录的成本价
"""

import sys
import requests
import json

def get_stock_code_with_prefix(code):
    """为股票代码添加市场前缀"""
    if code.startswith(('6', '5')):  # 沪市
        return f'sh{code}'
    elif code.startswith(('0', '3')):  # 深市
        return f'sz{code}'
    return code

def get_historical_prices(codes):
    """批量获取股票历史收盘价"""
    prefixed_codes = [get_stock_code_with_prefix(code) for code in codes]
    url = f'http://hq.sinajs.cn/list={",".join(prefixed_codes)}'
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f'请求失败: {e}', file=sys.stderr)
        return {}
    
    results = {}
    for line in response.text.split('\n'):
        if 'hq_str_' in line:
            code = line.split('hq_str_')[1].split('="')[0]
            data = line.split('"')[1].split(',')
            
            if len(data) > 3:
                results[code] = {
                    'name': data[0],
                    'open': float(data[1]) if data[1] else 0,
                    'close_yesterday': float(data[2]) if data[2] else 0,
                    'current': float(data[3]) if data[3] else 0,
                    'high': float(data[4]) if data[4] else 0,
                    'low': float(data[5]) if data[5] else 0
                }
    
    return results

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python get_historical_price.py <股票代码1> <股票代码2> ...')
        print('示例: python get_historical_price.py 603077 000651 000678')
        sys.exit(1)
    
    codes = sys.argv[1:]
    prices = get_historical_prices(codes)
    
    print(json.dumps(prices, ensure_ascii=False, indent=2))
