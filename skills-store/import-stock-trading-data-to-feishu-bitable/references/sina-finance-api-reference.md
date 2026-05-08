# 新浪财经 API 参考

## 实时行情接口

### 接口地址

```
http://hq.sinajs.cn/list={股票代码列表}
```

### 股票代码格式

A股代码需要添加市场前缀：

- **沪市**：`sh` + 6位代码（如 `sh600000`、`sh688001`）
  - 60开头：主板
  - 68开头：科创板
  - 51开头：基金

- **深市**：`sz` + 6位代码（如 `sz000001`、`sz300001`）
  - 00开头：主板
  - 30开头：创业板
  - 15开头：基金

```python
def get_stock_code_with_prefix(code):
    """为股票代码添加市场前缀"""
    if code.startswith(('6', '5')):  # 沪市
        return f'sh{code}'
    elif code.startswith(('0', '3')):  # 深市
        return f'sz{code}'
    return code
```

### 批量查询

支持一次查询多只股票，用逗号分隔：

```python
import requests

codes = ['sh600000', 'sz000001', 'sh688001']
url = f'http://hq.sinajs.cn/list={",".join(codes)}'
response = requests.get(url)
```

### 返回数据格式

返回文本格式，每行一只股票：

```
var hq_str_sh600000="浦发银行,8.50,8.48,8.52,8.55,8.47,...";
var hq_str_sz000001="平安银行,12.34,12.30,12.38,12.40,12.28,...";
```

### 数据字段解析

以逗号分隔的字段（共32个）：

```python
parts = line.split('"')[1].split(',')

stock_data = {
    'name': parts[0],           # 股票名称
    'open': float(parts[1]),    # 今日开盘价
    'close_yesterday': float(parts[2]),  # 昨日收盘价
    'current': float(parts[3]),  # 当前价格
    'high': float(parts[4]),     # 今日最高价
    'low': float(parts[5]),      # 今日最低价
    'bid': float(parts[6]),      # 竞买价（买一）
    'ask': float(parts[7]),      # 竞卖价（卖一）
    'volume': int(parts[8]),     # 成交量（股）
    'amount': float(parts[9]),   # 成交额（元）
    'date': parts[30],           # 日期 YYYY-MM-DD
    'time': parts[31],           # 时间 HH:MM:SS
}
```

### 使用场景

1. **获取实时价格**：用于更新持仓股票的当前价格
2. **获取昨收价**：用于估算历史卖出记录的成本价
3. **计算涨跌幅**：`(current - close_yesterday) / close_yesterday * 100`

### 注意事项

- 无需 API Key 或认证
- 无官方文档，属于非公开接口
- 交易时间外返回的是最后一次交易的数据
- 不保证长期稳定性，建议添加异常处理
- 港股代码格式：`hk` + 5位代码（如 `hk00700`）

### 错误处理示例

```python
try:
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    
    if 'hq_str_' not in response.text:
        print(f"未获取到股票数据: {code}")
        return None
    
    # 解析数据...
except requests.exceptions.Timeout:
    print(f"请求超时: {code}")
except requests.exceptions.RequestException as e:
    print(f"请求失败: {e}")
```