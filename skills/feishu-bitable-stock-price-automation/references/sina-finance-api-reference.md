# 新浪财经 API 参考文档

## API 基础信息

**Base URL**: `https://hq.sinajs.cn`

**认证方式**: 无需认证

**优势**:
- 完全免费
- 无需API Key
- 港股全覆盖
- 响应速度快
- 实时数据

---

## 获取港股实时行情

### 请求格式

```python
GET https://hq.sinajs.cn/list=hk{stock_code}
```

**参数说明**:
- `stock_code`: 5位数字港股代码，如 `00700`（腾讯）、`09988`（阿里巴巴）

### 示例代码

```python
import requests

def get_hk_stock_price(stock_code):
    """
    获取港股实时价格
    
    Args:
        stock_code: 5位数字代码，如 "00700"
    
    Returns:
        float: 当前价格
    """
    url = f"https://hq.sinajs.cn/list=hk{stock_code}"
    response = requests.get(url, timeout=10)
    response.encoding = 'gbk'  # 重要：新浪API返回GBK编码
    
    data = response.text.split(',')
    return float(data[6])  # 第7个字段是当前价格
```

### 响应格式

**原始响应**:
```
var hq_str_hk00700="腾讯控股,350.200,350.000,352.400,353.000,349.800,350.200,350.400,12500000,4375000000,0.200,0.057,352.400,349.800,2024-01-15,15:59:59,0";
```

**字段解析**:

| 索引 | 字段 | 示例值 | 说明 |
|------|------|--------|------|
| 0 | 股票名称 | 腾讯控股 | 中文名称 |
| 1 | 今日开盘价 | 350.200 | 港元 |
| 2 | 昨日收盘价 | 350.000 | 港元 |
| 3 | 最新价格 | 352.400 | 港元 |
| 4 | 最高价 | 353.000 | 港元 |
| 5 | 最低价 | 349.800 | 港元 |
| 6 | **当前价格** | 350.200 | **港元（最常用）** |
| 7 | 竞买价 | 350.400 | 港元 |
| 8 | 成交股数 | 12500000 | 股 |
| 9 | 成交金额 | 4375000000 | 港元 |
| 10 | 涨跌额 | 0.200 | 港元 |
| 11 | 涨跌幅 | 0.057 | 百分比（0.057 = 0.057%） |
| 12 | 最高价 | 352.400 | 港元 |
| 13 | 最低价 | 349.800 | 港元 |
| 14 | 日期 | 2024-01-15 | YYYY-MM-DD |
| 15 | 时间 | 15:59:59 | HH:MM:SS |
| 16 | 未知 | 0 | - |

---

## 批量获取行情

### 请求格式

```python
GET https://hq.sinajs.cn/list=hk00700,hk09988,hk01810
```

### 示例代码

```python
def get_multiple_hk_stocks(stock_codes):
    """
    批量获取港股价格
    
    Args:
        stock_codes: 股票代码列表，如 ["00700", "09988"]
    
    Returns:
        dict: {股票代码: 价格}
    """
    codes_str = ','.join([f'hk{code}' for code in stock_codes])
    url = f"https://hq.sinajs.cn/list={codes_str}"
    
    response = requests.get(url, timeout=10)
    response.encoding = 'gbk'
    
    prices = {}
    for line in response.text.strip().split('\n'):
        if 'hq_str_hk' in line:
            code = line.split('hq_str_hk')[1][:5]
            data = line.split('"')[1].split(',')
            prices[code] = float(data[6])
    
    return prices
```

---

## 其他市场支持

### A股

```python
# 上证
GET https://hq.sinajs.cn/list=sh600000

# 深证
GET https://hq.sinajs.cn/list=sz000001
```

### 美股

```python
# 纳斯达克
GET https://hq.sinajs.cn/list=gb_aapl  # Apple
GET https://hq.sinajs.cn/list=gb_tsla  # Tesla
```

---

## 注意事项

1. **编码问题**: 响应使用GBK编码，必须设置 `response.encoding = 'gbk'`
2. **交易时间**: 港股交易时间为工作日 09:30-12:00, 13:00-16:00（香港时间）
3. **延迟**: 实时数据，延迟约1-3秒
4. **限流**: 无官方限流说明，建议控制请求频率（每秒不超过10次）
5. **稳定性**: 免费服务，偶尔可能不稳定，建议添加重试逻辑

---

## 错误处理

```python
def get_hk_stock_price_safe(stock_code, max_retries=3):
    """
    带重试的安全获取价格
    """
    for attempt in range(max_retries):
        try:
            url = f"https://hq.sinajs.cn/list=hk{stock_code}"
            response = requests.get(url, timeout=10)
            response.encoding = 'gbk'
            
            if response.status_code != 200:
                raise Exception(f"HTTP {response.status_code}")
            
            data = response.text.split(',')
            if len(data) < 7:
                raise Exception("数据格式错误")
            
            price = float(data[6])
            if price <= 0:
                raise Exception("价格异常")
            
            return price
            
        except Exception as e:
            if attempt == max_retries - 1:
                raise Exception(f"获取价格失败: {e}")
            time.sleep(1)  # 重试前等待1秒
```

---

## 完整示例：更新飞书表格

```python
import requests
import time

def update_feishu_stock_prices(app_id, app_secret, app_token, table_id):
    # 1. 获取飞书token
    token = get_tenant_access_token(app_id, app_secret)
    
    # 2. 获取所有记录
    records = get_all_records(app_token, table_id, token)
    
    # 3. 批量获取股票价格
    stock_codes = [r['fields'].get('股票代码') for r in records if r['fields'].get('股票代码')]
    prices = get_multiple_hk_stocks(stock_codes)
    
    # 4. 批量更新飞书表格
    updates = []
    for record in records:
        code = record['fields'].get('股票代码')
        if code and code in prices:
            updates.append({
                'record_id': record['record_id'],
                'fields': {'当前价格': prices[code]}
            })
    
    batch_update_records(app_token, table_id, token, updates)
    print(f"✅ 已更新 {len(updates)} 条记录")
```
