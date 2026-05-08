#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将交易记录批量导入飞书多维表格

功能：
1. 清理表格中的现有记录（可选）
2. 批量创建交易记录
3. 自动转换日期为毫秒时间戳
4. 设置交易状态（持仓中/已清仓）

环境变量：
- FEISHU_APP_ID: 飞书应用ID
- FEISHU_APP_SECRET: 飞书应用密钥
"""

import os
import sys
import json
from datetime import datetime
from lark_oapi import Client
from lark_oapi.api.bitable.v1 import (
    ListAppTableRecordRequest,
    DeleteAppTableRecordRequest,
    CreateAppTableRecordRequest,
    AppTableRecord
)

def init_client():
    """初始化飞书客户端"""
    app_id = os.environ.get('FEISHU_APP_ID')
    app_secret = os.environ.get('FEISHU_APP_SECRET')
    
    if not app_id or not app_secret:
        print('错误: 请设置环境变量 FEISHU_APP_ID 和 FEISHU_APP_SECRET', file=sys.stderr)
        sys.exit(1)
    
    return Client.builder() \
        .app_id(app_id) \
        .app_secret(app_secret) \
        .build()

def clear_table(client, app_token, table_id):
    """清空表格中的所有记录"""
    request = ListAppTableRecordRequest.builder() \
        .app_token(app_token) \
        .table_id(table_id) \
        .build()
    
    response = client.bitable.app_table_record.list(request)
    
    if not response.success():
        print(f'获取记录失败: {response.msg}', file=sys.stderr)
        return False
    
    deleted_count = 0
    for record in response.data.items:
        delete_request = DeleteAppTableRecordRequest.builder() \
            .app_token(app_token) \
            .table_id(table_id) \
            .record_id(record.record_id) \
            .build()
        
        delete_response = client.bitable.app_table_record.delete(delete_request)
        if delete_response.success():
            deleted_count += 1
    
    print(f'已删除 {deleted_count} 条记录')
    return True

def date_to_timestamp(date_str):
    """将日期字符串转换为毫秒时间戳"""
    dt = datetime.strptime(date_str, '%Y%m%d')
    return int(dt.timestamp() * 1000)

def import_trades(client, app_token, table_id, trades):
    """批量导入交易记录"""
    success_count = 0
    
    for trade in trades:
        fields = {
            '股票代码': trade['code'],
            '股票名称': trade['name'],
            '买入日期': date_to_timestamp(trade['buy_date']),
            '买入价格': trade['buy_price'],
            '买入数量': trade['quantity'],
            '交易状态': trade['status']
        }
        
        # 如果已卖出，添加卖出信息
        if 'sell_date' in trade:
            fields['卖出日期'] = date_to_timestamp(trade['sell_date'])
            fields['卖出价格'] = trade['sell_price']
        
        request = CreateAppTableRecordRequest.builder() \
            .app_token(app_token) \
            .table_id(table_id) \
            .request_body(AppTableRecord.builder()
                .fields(fields)
                .build()) \
            .build()
        
        response = client.bitable.app_table_record.create(request)
        
        if response.success():
            success_count += 1
        else:
            print(f'导入失败 {trade["code"]}: {response.msg}', file=sys.stderr)
    
    print(f'成功导入 {success_count}/{len(trades)} 条记录')
    return success_count

if __name__ == '__main__':
    if len(sys.argv) < 4:
        print('用法: python import_to_feishu.py <app_token> <table_id> <trades.json> [--clear]')
        print('示例: python import_to_feishu.py bascnxxx tblxxx trades.json --clear')
        sys.exit(1)
    
    app_token = sys.argv[1]
    table_id = sys.argv[2]
    trades_file = sys.argv[3]
    should_clear = '--clear' in sys.argv
    
    # 读取交易数据
    with open(trades_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 合并所有交易记录
    all_trades = []
    if 't_plus_1' in data:
        all_trades.extend(data['t_plus_1'])
    if 'holdings' in data:
        all_trades.extend(data['holdings'])
    
    client = init_client()
    
    # 清空表格（如果指定）
    if should_clear:
        clear_table(client, app_token, table_id)
    
    # 导入记录
    import_trades(client, app_token, table_id, all_trades)
