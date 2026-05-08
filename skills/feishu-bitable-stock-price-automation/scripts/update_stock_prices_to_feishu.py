#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞书多维表格股票价格自动更新脚本

功能：
1. 从新浪财经API获取港股实时价格
2. 通过飞书API更新到多维表格
3. 支持批量更新所有持仓股票

使用方法：
1. 配置环境变量：FEISHU_APP_ID, FEISHU_APP_SECRET
2. 运行：python update_stock_prices_to_feishu.py
3. 配置crontab定时执行：0 */1 * * * /path/to/update_stock_prices_to_feishu.py
"""

import os
import requests
from datetime import datetime

# 飞书配置
APP_ID = os.getenv('FEISHU_APP_ID', 'cli_a90f0d73447bdcb3')
APP_SECRET = os.getenv('FEISHU_APP_SECRET', 'your_app_secret_here')
APP_TOKEN = 'A1SWwuPuziT3YrkzS66cAYqNnrc'
TABLE_ID = 'blkLOWun25HVMd32'

def get_tenant_access_token(app_id, app_secret):
    """
    获取飞书tenant_access_token
    """
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": app_id,
        "app_secret": app_secret
    }
    response = requests.post(url, json=payload)
    data = response.json()
    if data.get('code') == 0:
        return data['tenant_access_token']
    else:
        raise Exception(f"获取token失败: {data}")

def get_hk_stock_price(stock_code):
    """
    从新浪财经API获取港股实时价格
    
    Args:
        stock_code: 5位数字代码，如 "00700"
    
    Returns:
        float: 当前价格
    """
    url = f"https://hq.sinajs.cn/list=hk{stock_code}"
    try:
        response = requests.get(url, timeout=10)
        response.encoding = 'gbk'
        data = response.text.split(',')
        if len(data) > 6:
            price = float(data[6])  # 第7个字段是当前价格
            return price
        else:
            print(f"警告: 股票代码 {stock_code} 数据格式异常")
            return None
    except Exception as e:
        print(f"错误: 获取股票 {stock_code} 价格失败 - {e}")
        return None

def get_all_records(app_token, table_id, token):
    """
    获取多维表格所有记录
    """
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"page_size": 500}
    
    all_records = []
    has_more = True
    page_token = None
    
    while has_more:
        if page_token:
            params['page_token'] = page_token
        
        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        
        if data.get('code') == 0:
            all_records.extend(data['data']['items'])
            has_more = data['data'].get('has_more', False)
            page_token = data['data'].get('page_token')
        else:
            print(f"获取记录失败: {data}")
            break
    
    return all_records

def update_record_price(app_token, table_id, token, record_id, price):
    """
    更新单条记录的当前价格
    """
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records/{record_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "fields": {
            "当前价格": price
        }
    }
    
    response = requests.put(url, headers=headers, json=payload)
    return response.json()

def main():
    """
    主函数：批量更新所有持仓股票价格
    """
    print(f"[{datetime.now()}] 开始更新股票价格...")
    
    # 获取token
    try:
        token = get_tenant_access_token(APP_ID, APP_SECRET)
        print("✓ 获取飞书token成功")
    except Exception as e:
        print(f"✗ 获取token失败: {e}")
        return
    
    # 获取所有记录
    records = get_all_records(APP_TOKEN, TABLE_ID, token)
    print(f"✓ 获取到 {len(records)} 条记录")
    
    # 筛选持仓中的股票
    holding_records = [
        r for r in records 
        if r['fields'].get('交易状态') == '持仓中'
    ]
    print(f"✓ 其中持仓中的股票: {len(holding_records)} 条")
    
    # 批量更新价格
    success_count = 0
    fail_count = 0
    
    for record in holding_records:
        stock_code = record['fields'].get('股票代码', '')
        stock_name = record['fields'].get('股票名称', '')
        record_id = record['record_id']
        
        if not stock_code:
            print(f"  跳过: {stock_name} (无股票代码)")
            continue
        
        # 获取实时价格
        price = get_hk_stock_price(stock_code)
        
        if price:
            # 更新到飞书
            result = update_record_price(APP_TOKEN, TABLE_ID, token, record_id, price)
            
            if result.get('code') == 0:
                print(f"  ✓ {stock_name} ({stock_code}): {price} HKD")
                success_count += 1
            else:
                print(f"  ✗ {stock_name} 更新失败: {result.get('msg')}")
                fail_count += 1
        else:
            print(f"  ✗ {stock_name} ({stock_code}): 获取价格失败")
            fail_count += 1
    
    print(f"\n[{datetime.now()}] 更新完成")
    print(f"成功: {success_count} 条 | 失败: {fail_count} 条")

if __name__ == "__main__":
    main()
