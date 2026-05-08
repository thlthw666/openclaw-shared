#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解析券商交割单并分类交易记录

功能：
1. 读取GBK编码的交割单文件
2. 解析交易记录（买入/卖出）
3. 分类为：T+1短线、新建持仓、历史卖出
4. 输出结构化JSON数据
"""

import sys
from datetime import datetime
from collections import defaultdict
import json

def parse_delivery_note(filepath):
    """解析交割单文件"""
    trades = []
    
    with open(filepath, 'r', encoding='gbk') as f:
        lines = f.readlines()
    
    # 跳过表头
    for line in lines[1:]:
        if not line.strip():
            continue
            
        parts = line.split()
        if len(parts) < 10:
            continue
            
        trade = {
            'date': parts[0],
            'code': parts[1],
            'name': parts[2],
            'action': '买入' if '买入' in parts[3] else '卖出',
            'quantity': abs(float(parts[4])),
            'price': float(parts[5]),
            'amount': float(parts[6]),
            'commission': float(parts[7]),
            'stamp_tax': float(parts[8]),
            'transfer_fee': float(parts[9])
        }
        trades.append(trade)
    
    return trades

def classify_trades(trades):
    """分类交易记录"""
    # 按股票代码分组
    stock_trades = defaultdict(lambda: {'buy': [], 'sell': []})
    
    for trade in trades:
        code = trade['code']
        if trade['action'] == '买入':
            stock_trades[code]['buy'].append(trade)
        else:
            stock_trades[code]['sell'].append(trade)
    
    # 分类结果
    t_plus_1 = []  # T+1短线
    holdings = []  # 新建持仓
    historical_sells = []  # 历史卖出
    
    for code, records in stock_trades.items():
        buys = sorted(records['buy'], key=lambda x: x['date'])
        sells = sorted(records['sell'], key=lambda x: x['date'])
        
        if buys and sells:
            # 有买有卖，判断是否T+1
            for sell in sells:
                matched = False
                for buy in buys:
                    buy_date = datetime.strptime(buy['date'], '%Y%m%d')
                    sell_date = datetime.strptime(sell['date'], '%Y%m%d')
                    days_diff = (sell_date - buy_date).days
                    
                    if 0 <= days_diff <= 2:  # T+1或T+2
                        t_plus_1.append({
                            'code': code,
                            'name': buy['name'],
                            'buy_date': buy['date'],
                            'buy_price': buy['price'],
                            'sell_date': sell['date'],
                            'sell_price': sell['price'],
                            'quantity': buy['quantity'],
                            'status': '已清仓'
                        })
                        matched = True
                        break
                
                if not matched:
                    historical_sells.append(sell)
        
        elif buys and not sells:
            # 只有买入，新建持仓
            for buy in buys:
                holdings.append({
                    'code': code,
                    'name': buy['name'],
                    'buy_date': buy['date'],
                    'buy_price': buy['price'],
                    'quantity': buy['quantity'],
                    'status': '持仓中'
                })
        
        elif sells and not buys:
            # 只有卖出，历史卖出
            historical_sells.extend(sells)
    
    return {
        't_plus_1': t_plus_1,
        'holdings': holdings,
        'historical_sells': historical_sells
    }

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python parse_delivery_note.py <交割单文件路径>')
        sys.exit(1)
    
    filepath = sys.argv[1]
    trades = parse_delivery_note(filepath)
    classified = classify_trades(trades)
    
    print(json.dumps(classified, ensure_ascii=False, indent=2))
