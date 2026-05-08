---
name: "import-stock-trading-data-to-feishu-bitable"
description: "将股票交割单数据导入飞书多维表格并实现自动化更新。适用于：需要整理券商交割单、导入股票交易记录到飞书、自动更新持仓价格、计算盈亏和持仓天数、对比基准指数涨跌幅等场景。即使用户只是说'帮我整理交割单'、'把交易记录导入表格'、'更新股票价格'、'计算收益率'，也应触发此技能。支持A股和港股，可处理T+1短线交易、长期持仓、历史卖出记录等多种交易类型。"
metadata: { "openclaw": { "emoji": "📊" } }
---

# 股票交割单数据导入飞书多维表格

将券商交割单数据批量导入飞书多维表格，并实现持仓天数、当前价格、盈亏金额、盈利率的自动计算和定时更新。

## 适用场景

- 需要将券商导出的交割单（TXT/CSV格式）整理成结构化数据
- 想在飞书多维表格中管理股票持仓和交易记录
- 需要自动更新股票实时价格，无需手动查询
- 想自动计算持仓天数、盈亏金额、盈利率等指标
- 需要对比个股表现与基准指数（如沪深300）的涨跌幅
- 管理A股或港股交易记录，或两者混合

## 实施步骤

### 1. 解析交割单数据

交割单通常是券商导出的TXT或CSV文件，包含以下关键字段：
- 发生日期、证券代码、证券名称
- 买卖标志（买入/卖出）
- 成交数量、成交价格、成交金额
- 佣金、印花税、过户费等费用

**为什么要先解析**：交割单格式因券商而异，需要先识别字段结构，才能正确提取数据。

```python
# 读取交割单（通常是GBK编码）
with open('交割单.txt', 'r', encoding='gbk') as f:
    lines = f.readlines()

# 解析每行交易记录
for line in lines:
    if '证券买入' in line or '证券卖出' in line:
        parts = line.split()
        date = parts[0]
        code = parts[1]
        name = parts[2]
        action = '买入' if '买入' in line else '卖出'
        quantity = float(parts[4])
        price = float(parts[5])
```

### 2. 分类交易记录

根据买卖时间关系，将交易分为三类：

**T+1短线交易**：当天或次日买入并卖出
- 有完整的买入价、卖出价、买入日期、卖出日期
- 可直接计算盈亏
- 交易状态标记为"已清仓"

**新建持仓**：只有买入记录，尚未卖出
- 有买入价、买入日期、买入数量
- 卖出价和卖出日期为空
- 交易状态标记为"持仓中"
- 需要定时更新"当前价格"字段

**历史卖出**：只有卖出记录，买入记录不在本次交割单中
- 需要通过历史行情API获取买入日期前一天的收盘价作为估算成本价
- 或者手动补充成本价信息

**为什么要分类**：不同类型的记录需要不同的数据处理逻辑，分类后可以批量处理，提高效率。

### 3. 获取历史收盘价（针对历史卖出记录）

对于只有卖出记录的股票，使用新浪财经API获取卖出日期前一天的收盘价作为成本价估算：

```python
import requests

# A股代码需要加前缀：sh（上海）或sz（深圳）
def get_stock_code_with_prefix(code):
    if code.startswith(('6', '5')):  # 沪市
        return f'sh{code}'
    elif code.startswith(('0', '3')):  # 深市
        return f'sz{code}'
    return code

# 获取历史收盘价
codes = ['sh603077', 'sz000651', 'sz000678']  # 示例
url = f'http://hq.sinajs.cn/list={",".join(codes)}'
response = requests.get(url)

# 解析返回数据
for line in response.text.split('\n'):
    if 'hq_str_' in line:
        parts = line.split('"')[1].split(',')
        close_price = float(parts[2])  # 昨收价
```

**为什么用新浪API**：新浪财经API稳定可靠，无需认证，返回数据包含实时价、昨收价、开盘价等完整信息。东方财富API在某些网络环境下可能连接超时。

### 4. 创建或清理飞书表格

如果表格中已有其他数据（如港股记录），需要先清理：

```python
from lark_oapi import Client
from lark_oapi.api.bitable.v1 import *

client = Client.builder() \
    .app_id(os.environ.get("FEISHU_APP_ID")) \
    .app_secret(os.environ.get("FEISHU_APP_SECRET")) \
    .build()

# 列出所有记录
request = ListAppTableRecordRequest.builder() \
    .app_token("your_app_token") \
    .table_id("your_table_id") \
    .build()

response = client.bitable.app_table_record.list(request)

# 批量删除
for record in response.data.items:
    delete_request = DeleteAppTableRecordRequest.builder() \
        .app_token("your_app_token") \
        .table_id("your_table_id") \
        .record_id(record.record_id) \
        .build()
    client.bitable.app_table_record.delete(delete_request)
```

**为什么要清理**：避免A股和港股数据混杂，或者避免重复导入相同的交易记录。

### 5. 批量录入交易记录

将解析好的交易数据批量写入飞书表格：

```python
# 准备记录数据
records = []
for trade in trades:
    record = {
        "fields": {
            "股票代码": trade['code'],
            "股票名称": trade['name'],
            "买入日期": int(trade['buy_date'].timestamp() * 1000),  # 毫秒时间戳
            "买入价格": trade['buy_price'],
            "买入数量": trade['quantity'],
            "交易状态": "持仓中" if trade['status'] == 'holding' else "已清仓"
        }
    }
    
    # 如果已卖出，添加卖出信息
    if trade['status'] == 'sold':
        record['fields']['卖出日期'] = int(trade['sell_date'].timestamp() * 1000)
        record['fields']['卖出价格'] = trade['sell_price']
    
    records.append(record)

# 批量创建记录
for record in records:
    request = CreateAppTableRecordRequest.builder() \
        .app_token("your_app_token") \
        .table_id("your_table_id") \
        .request_body(AppTableRecord.builder()
            .fields(record['fields'])
            .build()) \
        .build()
    
    response = client.bitable.app_table_record.create(request)
```

**关键细节**：
- 日期字段必须使用毫秒时间戳（`timestamp() * 1000`）
- 单选字段的值必须与表格中预设的选项完全匹配
- 数字字段直接传入float或int类型

### 6. 配置持仓天数自动计算

将"持仓天数"字段从普通数字字段改为公式字段，实现每天自动更新：

```python
# 删除原有字段
delete_request = DeleteAppTableFieldRequest.builder() \
    .app_token("your_app_token") \
    .table_id("your_table_id") \
    .field_id("原字段ID") \
    .build()

client.bitable.app_table_field.delete(delete_request)

# 重新创建为公式字段
create_request = CreateAppTableFieldRequest.builder() \
    .app_token("your_app_token") \
    .table_id("your_table_id") \
    .request_body(AppTableField.builder()
        .field_name("持仓天数")
        .type(20)  # 公式字段
        .property(AppTableFieldProperty.builder()
            .formula("DAYS(TODAY(), {买入日期})")
            .build())
        .build()) \
    .build()

client.bitable.app_table_field.create(create_request)
```

**为什么用公式字段**：公式字段会自动计算，无需定时脚本更新。每次打开表格时，持仓天数都是最新的。

### 7. 创建价格更新脚本

创建定时脚本 `update_stock_prices.py`，每小时自动更新持仓股票的实时价格：

```python
import requests
import os
from lark_oapi import Client
from lark_oapi.api.bitable.v1 import *

# 初始化飞书客户端
client = Client.builder() \
    .app_id(os.environ.get("FEISHU_APP_ID")) \
    .app_secret(os.environ.get("FEISHU_APP_SECRET")) \
    .build()

APP_TOKEN = "your_app_token"
TABLE_ID = "your_table_id"

# 获取所有持仓记录
request = ListAppTableRecordRequest.builder() \
    .app_token(APP_TOKEN) \
    .table_id(TABLE_ID) \
    .filter('CurrentValue.[交易状态] = "持仓中"') \
    .build()

response = client.bitable.app_table_record.list(request)

# 提取股票代码
stock_codes = []
record_map = {}
for record in response.data.items:
    code = record.fields.get('股票代码')
    stock_codes.append(code)
    record_map[code] = record.record_id

# 批量获取实时价格
codes_with_prefix = [get_stock_code_with_prefix(code) for code in stock_codes]
url = f'http://hq.sinajs.cn/list={",".join(codes_with_prefix)}'
data = requests.get(url).text

# 解析价格并更新
for line in data.split('\n'):
    if 'hq_str_' in line:
        code = line.split('_')[2].split('=')[0][2:]  # 提取原始代码
        parts = line.split('"')[1].split(',')
        current_price = float(parts[3])  # 当前价
        
        # 更新飞书表格
        update_request = UpdateAppTableRecordRequest.builder() \
            .app_token(APP_TOKEN) \
            .table_id(TABLE_ID) \
            .record_id(record_map[code]) \
            .request_body(AppTableRecord.builder()
                .fields({"当前价格": current_price})
                .build()) \
            .build()
        
        client.bitable.app_table_record.update(update_request)

print(f"已更新 {len(stock_codes)} 只股票的价格")
```

**为什么需要定时脚本**：飞书多维表格的公式字段无法调用外部API，必须通过脚本定时更新。

### 8. 修复盈利金额和盈利率计算

**问题**：如果将盈利金额设为公式字段 `({卖出价格}-{买入价格})×{买入数量}`，持仓中的股票因"卖出价格"为空会导致计算错误。

**解决方案**：将盈利金额和盈利率改为普通数字字段，通过脚本根据交易状态智能计算：

```python
# 创建计算脚本 calculate_profit.py
for record in records:
    status = record.fields.get('交易状态')
    buy_price = record.fields.get('买入价格')
    quantity = record.fields.get('买入数量')
    
    if status == '持仓中':
        current_price = record.fields.get('当前价格')
        profit = (current_price - buy_price) * quantity
    else:  # 已清仓
        sell_price = record.fields.get('卖出价格')
        profit = (sell_price - buy_price) * quantity
    
    profit_rate = profit / (buy_price * quantity) * 100
    
    # 更新记录
    update_request = UpdateAppTableRecordRequest.builder() \
        .app_token(APP_TOKEN) \
        .table_id(TABLE_ID) \
        .record_id(record.record_id) \
        .request_body(AppTableRecord.builder()
            .fields({
                "盈利金额": round(profit, 2),
                "盈利率": round(profit_rate, 2)
            })
            .build()) \
        .build()
    
    client.bitable.app_table_record.update(update_request)
```

**为什么不用公式字段**：公式字段无法实现条件逻辑（if-else），而盈亏计算需要根据"持仓中"或"已清仓"选择不同的价格字段。

### 9. 计算同期基准涨跌幅

使用沪深300ETF（510300.SH）作为基准，计算同期涨跌幅用于对比个股表现：

```python
# 获取基准数据
base_date = '2026-04-27'  # 交易开始前一天
base_price = 4.782  # 基准收盘价

dates_prices = {
    '2026-04-28': 4.770,  # -0.25%
    '2026-04-29': 4.821,  # +0.82%
    '2026-04-30': 4.824   # +0.88%
}

# 为每条记录计算基准涨跌幅
for record in records:
    buy_date = record.fields.get('买入日期')
    sell_date = record.fields.get('卖出日期')
    
    # 使用卖出日期（已清仓）或当前日期（持仓中）
    target_date = sell_date if sell_date else datetime.now().strftime('%Y-%m-%d')
    
    if target_date in dates_prices:
        benchmark_change = (dates_prices[target_date] - base_price) / base_price * 100
        
        # 更新记录
        update_request = UpdateAppTableRecordRequest.builder() \
            .app_token(APP_TOKEN) \
            .table_id(TABLE_ID) \
            .record_id(record.record_id) \
            .request_body(AppTableRecord.builder()
                .fields({"同期基准涨跌幅": round(benchmark_change, 2)})
                .build()) \
            .build()
        
        client.bitable.app_table_record.update(update_request)
```

**为什么需要基准对比**：单看个股盈亏无法判断是否跑赢大盘。对比基准涨跌幅可以评估选股能力。

### 10. 配置定时任务

将价格更新和盈亏计算脚本加入crontab，实现自动化：

```bash
# 编辑crontab
crontab -e

# 添加定时任务（每小时更新一次）
0 * * * * cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/update_stock_prices.py >> logs/price_update.log 2>&1
5 * * * * cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/calculate_profit.py >> logs/profit_calc.log 2>&1
```

**为什么分两个脚本**：价格更新和盈亏计算是独立的逻辑，分开执行可以避免一个失败影响另一个，也便于单独调试。

## 常见问题和解决方案

### ❌ 日期字段显示错误（如显示为2025年而非2026年）

**原因**：使用了错误的时间戳格式。Python的 `datetime.timestamp()` 返回秒级时间戳，但飞书需要毫秒级。

**解决方案**：
```python
# 错误写法
timestamp = int(datetime.timestamp())  # 秒级

# 正确写法
timestamp = int(datetime.timestamp() * 1000)  # 毫秒级
```

### ❌ 公式字段无法处理空值导致计算错误

**原因**：公式 `({卖出价格}-{买入价格})×{买入数量}` 中，持仓股票的"卖出价格"为空，导致结果为空或错误。

**解决方案**：将盈利金额改为普通数字字段，通过脚本根据交易状态选择不同的价格字段计算。

### ❌ 东方财富API连接超时

**原因**：东方财富API `http://push2.eastmoney.com/api/qt/stock/get` 在某些网络环境下不稳定。

**解决方案**：改用新浪财经API `http://hq.sinajs.cn/list=`，稳定性更好且无需认证。

### ❌ 股票代码前缀错误导致无法获取价格

**原因**：新浪API要求A股代码加前缀（sh或sz），但交割单中的代码不带前缀。

**解决方案**：
```python
def get_stock_code_with_prefix(code):
    if code.startswith(('6', '5')):  # 沪市：600xxx, 601xxx, 688xxx, 510xxx
        return f'sh{code}'
    elif code.startswith(('0', '3')):  # 深市：000xxx, 002xxx, 300xxx
        return f'sz{code}'
    return code
```

### ❌ 同一只股票多次买入如何处理

**原因**：如博纳影业在4/29买入400股，4/30又买入400股，是合并还是分开记录？

**解决方案**：
- **分开记录**：便于追踪每笔交易的盈亏和持仓时间
- **合并记录**：计算平均成本价，简化持仓管理

本技能采用分开记录的方式，每笔买入都是独立的记录。

## 核心代码和配置

### 完整的价格更新脚本

```python
#!/usr/bin/env python3
# scripts/update_stock_prices.py

import requests
import os
from lark_oapi import Client
from lark_oapi.api.bitable.v1 import *

def get_stock_code_with_prefix(code):
    """为A股代码添加市场前缀"""
    if code.startswith(('6', '5')):
        return f'sh{code}'
    elif code.startswith(('0', '3')):
        return f'sz{code}'
    return code

def main():
    # 初始化飞书客户端
    client = Client.builder() \
        .app_id(os.environ.get("FEISHU_APP_ID")) \
        .app_secret(os.environ.get("FEISHU_APP_SECRET")) \
        .build()
    
    APP_TOKEN = os.environ.get("FEISHU_APP_TOKEN")
    TABLE_ID = os.environ.get("FEISHU_TABLE_ID")
    
    # 获取所有持仓记录
    request = ListAppTableRecordRequest.builder() \
        .app_token(APP_TOKEN) \
        .table_id(TABLE_ID) \
        .filter('CurrentValue.[交易状态] = "持仓中"') \
        .build()
    
    response = client.bitable.app_table_record.list(request)
    
    if not response.data.items:
        print("没有持仓记录需要更新")
        return
    
    # 提取股票代码
    stock_codes = []
    record_map = {}
    for record in response.data.items:
        code = record.fields.get('股票代码')
        stock_codes.append(code)
        record_map[code] = record.record_id
    
    # 批量获取实时价格
    codes_with_prefix = [get_stock_code_with_prefix(code) for code in stock_codes]
    url = f'http://hq.sinajs.cn/list={",".join(codes_with_prefix)}'
    
    try:
        data = requests.get(url, timeout=10).text
    except Exception as e:
        print(f"获取价格失败: {e}")
        return
    
    # 解析价格并更新
    updated_count = 0
    for line in data.split('\n'):
        if 'hq_str_' in line and '=""' not in line:
            code = line.split('_')[2].split('=')[0][2:]
            parts = line.split('"')[1].split(',')
            current_price = float(parts[3])
            
            # 更新飞书表格
            update_request = UpdateAppTableRecordRequest.builder() \
                .app_token(APP_TOKEN) \
                .table_id(TABLE_ID) \
                .record_id(record_map[code]) \
                .request_body(AppTableRecord.builder()
                    .fields({"当前价格": current_price})
                    .build()) \
                .build()
            
            client.bitable.app_table_record.update(update_request)
            updated_count += 1
    
    print(f"已更新 {updated_count}/{len(stock_codes)} 只股票的价格")

if __name__ == "__main__":
    main()
```

### 完整的盈亏计算脚本

```python
#!/usr/bin/env python3
# scripts/calculate_profit.py

import os
from lark_oapi import Client
from lark_oapi.api.bitable.v1 import *

def main():
    client = Client.builder() \
        .app_id(os.environ.get("FEISHU_APP_ID")) \
        .app_secret(os.environ.get("FEISHU_APP_SECRET")) \
        .build()
    
    APP_TOKEN = os.environ.get("FEISHU_APP_TOKEN")
    TABLE_ID = os.environ.get("FEISHU_TABLE_ID")
    
    # 获取所有记录
    request = ListAppTableRecordRequest.builder() \
        .app_token(APP_TOKEN) \
        .table_id(TABLE_ID) \
        .build()
    
    response = client.bitable.app_table_record.list(request)
    
    updated_count = 0
    for record in response.data.items:
        status = record.fields.get('交易状态')
        buy_price = record.fields.get('买入价格')
        quantity = record.fields.get('买入数量')
        
        if not buy_price or not quantity:
            continue
        
        # 根据交易状态选择价格
        if status == '持仓中':
            current_price = record.fields.get('当前价格')
            if not current_price:
                continue
            profit = (current_price - buy_price) * quantity
        else:  # 已清仓
            sell_price = record.fields.get('卖出价格')
            if not sell_price:
                continue
            profit = (sell_price - buy_price) * quantity
        
        profit_rate = profit / (buy_price * quantity) * 100
        
        # 更新记录
        update_request = UpdateAppTableRecordRequest.builder() \
            .app_token(APP_TOKEN) \
            .table_id(TABLE_ID) \
            .record_id(record.record_id) \
            .request_body(AppTableRecord.builder()
                .fields({
                    "盈利金额": round(profit, 2),
                    "盈利率": round(profit_rate, 2)
                })
                .build()) \
            .build()
        
        client.bitable.app_table_record.update(update_request)
        updated_count += 1
    
    print(f"已更新 {updated_count} 条记录的盈亏数据")

if __name__ == "__main__":
    main()
```

### 飞书表格字段结构

```
字段名称          字段类型      说明
-------------------------------------------------
股票代码          文本          6位数字代码
股票名称          文本          中文名称
买入日期          日期          毫秒时间戳
买入价格          数字          保留2位小数
买入数量          数字          整数
卖出日期          日期          毫秒时间戳（持仓中为空）
卖出价格          数字          保留2位小数（持仓中为空）
当前价格          数字          脚本自动更新
持仓天数          公式          DAYS(TODAY(), {买入日期})
盈利金额          数字          脚本计算
盈利率            数字          脚本计算，单位%
同期基准涨跌幅    数字          单位%
交易状态          单选          持仓中/已清仓
```

## 环境和前置条件

### 必需的环境变量

```bash
export FEISHU_APP_ID="cli_xxxxxxxxxxxxx"
export FEISHU_APP_SECRET="xxxxxxxxxxxxxxxxxxxxx"
export FEISHU_APP_TOKEN="bascnxxxxxxxxxxxxxx"  # 多维表格的app_token
export FEISHU_TABLE_ID="tblxxxxxxxxxx"  # 表格ID
```

### Python依赖

```bash
pip install lark-oapi requests
```

### 飞书应用权限

需要在飞书开放平台配置以下权限：
- `bitable:app`：读取多维表格应用信息
- `bitable:app:readonly`：读取多维表格数据
- `bitable:app:write`：写入多维表格数据

### 数据源API

- **新浪财经API**：`http://hq.sinajs.cn/list=` - 获取A股实时行情
- **备用方案**：东方财富API `http://push2.eastmoney.com/api/qt/stock/get`（可能不稳定）

## 配套文件

- `scripts/update_stock_prices.py` - 定时更新持仓股票的实时价格
- `scripts/calculate_profit.py` - 计算盈利金额和盈利率
- `scripts/update_benchmark.py` - 更新基准指数涨跌幅（可选）

## Companion files

- `scripts/parse_delivery_note.py` — automation script
- `scripts/get_historical_price.py` — automation script
- `scripts/import_to_feishu.py` — automation script
- `references/feishu-bitable-api-reference.md` — reference documentation
- `references/sina-finance-api-reference.md` — reference documentation