# TradingAgents-CN OpenClaw集成

## 🎯 集成目标

在OpenClaw中实现：**输入股票代码 → 生成综合研究报告**

---

## 🔌 集成方式

### 方式一：API调用（推荐）

#### 前置条件

1. TradingAgents-CN后端运行在 `http://localhost:8000`
2. 已配置模型API密钥
3. 已同步股票数据

#### 集成代码

```python
import requests
import json

async def analyze_stock(stock_code: str, depth: str = "standard") -> dict:
    """
    调用TradingAgents-CN API分析股票
    
    Args:
        stock_code: 股票代码，如 "600519.SH"
        depth: 分析深度 "quick" | "standard" | "deep"
    
    Returns:
        分析报告字典
    """
    
    # API端点
    url = "http://localhost:8000/api/analyze"
    
    # 请求参数
    payload = {
        "stock": stock_code,
        "depth": depth,
        "format": "json"  # 返回JSON而非PDF
    }
    
    # 发起请求
    response = requests.post(url, json=payload, timeout=600)
    
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API调用失败: {response.text}")


async def format_report(report: dict) -> str:
    """
    格式化报告为Markdown
    
    Args:
        report: API返回的报告数据
    
    Returns:
        格式化的Markdown文本
    """
    
    markdown = f"""
# {report['stock_name']} ({report['stock_code']}) 投资分析报告

**生成时间**: {report['timestamp']}  
**分析深度**: {report['depth']}  
**风险等级**: {report['risk_level']}

---

## 📊 核心观点

{report['summary']}

---

## 💡 投资建议

**操作建议**: {report['recommendation']['action']}  
**目标价位**: {report['recommendation']['target_price']}  
**止损位**: {report['recommendation']['stop_loss']}  
**建议仓位**: {report['recommendation']['position_size']}  
**持有周期**: {report['recommendation']['holding_period']}

---

## 📈 技术分析

{report['technical_analysis']}

**关键指标**:
- 趋势: {report['technical']['trend']}
- 支撑位: {report['technical']['support']}
- 阻力位: {report['technical']['resistance']}
- RSI: {report['technical']['rsi']}
- MACD: {report['technical']['macd']}

---

## 📊 基本面分析

{report['fundamental_analysis']}

**财务指标**:
- PE: {report['fundamental']['pe']}
- PB: {report['fundamental']['pb']}
- ROE: {report['fundamental']['roe']}
- 营收增长: {report['fundamental']['revenue_growth']}
- 净利润增长: {report['fundamental']['profit_growth']}

---

## 📰 情绪分析

{report['sentiment_analysis']}

**市场情绪**:
- 新闻热度: {report['sentiment']['news_heat']}
- 资金流向: {report['sentiment']['fund_flow']}
- 机构观点: {report['sentiment']['institutional_view']}

---

## ⚠️ 风险评估

{report['risk_analysis']}

**风险因素**:
{chr(10).join([f"- {risk}" for risk in report['risks']])}

---

## 📋 完整报告

PDF报告已生成：{report['pdf_url']}

---

*本报告由AI生成，仅供参考，不构成投资建议*
"""
    
    return markdown


# OpenClaw技能入口函数
async def stock_analysis_skill(user_input: str) -> str:
    """
    OpenClaw技能入口：股票分析
    
    Args:
        user_input: 用户输入，如 "分析600519"
    
    Returns:
        分析报告Markdown
    """
    
    # 提取股票代码
    import re
    
    # 支持的格式：
    # "分析600519" → "600519.SH"
    # "600519.SH"
    # "贵州茅台"
    
    # 匹配6位数字（A股）
    match = re.search(r'\\b(\\d{6})\\b', user_input)
    if match:
        code = match.group(1)
        # 判断上海/深圳
        if code.startswith('6'):
            stock_code = f"{code}.SH"
        else:
            stock_code = f"{code}.SZ"
    else:
        # 提取完整代码
        match = re.search(r'\\b(\\d{6}\\.(SH|SZ|HK))\\b', user_input)
        if match:
            stock_code = match.group(1)
        else:
            return "❌ 无法识别股票代码，请输入如：600519 或 600519.SH"
    
    # 确定分析深度
    if "快速" in user_input or "简单" in user_input:
        depth = "quick"
    elif "深度" in user_input or "详细" in user_input:
        depth = "deep"
    else:
        depth = "standard"
    
    try:
        # 调用分析API
        print(f"🔍 正在分析 {stock_code}（{depth}模式）...")
        report = await analyze_stock(stock_code, depth)
        
        # 格式化输出
        markdown = await format_report(report)
        
        return markdown
        
    except Exception as e:
        return f"""
❌ 分析失败

**错误信息**: {str(e)}

**排查建议**:
1. 检查TradingAgents-CN是否运行：`docker-compose ps`
2. 检查股票代码格式是否正确
3. 确认已同步该股票的数据
4. 查看后端日志：`docker-compose logs backend`

**帮助文档**: skills/trading-agents-cn/TROUBLESHOOTING.md
"""
```

---

## 🎮 使用示例

### 示例1：基础分析

```
用户: 分析600519

OpenClaw:
🔍 正在分析 600519.SH（standard模式）...
⏱️ 预计需要15-20分钟...

[15分钟后]

# 贵州茅台 (600519.SH) 投资分析报告

**生成时间**: 2026-02-13 14:45:00  
**风险等级**: 中等

## 📊 核心观点
贵州茅台作为白酒行业龙头，基本面稳健...
[完整报告]
```

### 示例2：快速分析

```
用户: 快速分析000858

OpenClaw:
🔍 正在分析 000858.SZ（quick模式）...
⏱️ 预计需要5-10分钟...
```

### 示例3：深度分析

```
用户: 深度分析300750.SZ

OpenClaw:
🔍 正在分析 300750.SZ（deep模式）...
⏱️ 预计需要30-40分钟...
```

---

## 🔧 配置说明

### 1. 修改API端点

如果TradingAgents-CN不在本地运行：

```python
# 在 analyze_stock 函数中修改
url = "http://your-server:8000/api/analyze"
```

### 2. 调整超时时间

```python
# 深度分析可能需要更长时间
response = requests.post(url, json=payload, timeout=1800)  # 30分钟
```

### 3. 启用缓存

```python
import hashlib
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_report(stock_code: str, date: str) -> dict:
    """缓存当天的分析结果"""
    # 实现缓存逻辑
    pass
```

---

## 📋 支持的命令格式

### 基础格式

```
分析600519           → 600519.SH 标准分析
分析000858           → 000858.SZ 标准分析
分析300750           → 300750.SZ 标准分析
```

### 指定交易所

```
分析600519.SH        → 上海证券交易所
分析000858.SZ        → 深圳证券交易所
分析00700.HK         → 香港交易所
分析AAPL             → 美国股市
```

### 指定深度

```
快速分析600519       → quick模式（5-10分钟）
分析600519           → standard模式（15-20分钟）
深度分析600519       → deep模式（30-40分钟）
```

### 批量分析

```python
# 扩展功能：批量对比
stocks = ["600519.SH", "000858.SZ", "000568.SZ"]
for stock in stocks:
    report = await analyze_stock(stock, "quick")
    print(f"{stock}: {report['recommendation']['action']}")
```

---

## 🚀 高级集成

### 1. 流式输出

```python
async def stream_analysis(stock_code: str):
    """流式显示分析进度"""
    
    print(f"🔍 开始分析 {stock_code}")
    print("📊 [1/5] 加载历史数据...")
    print("🤖 [2/5] 启动技术分析师...")
    print("📈 [3/5] 启动基本面分析师...")
    print("📰 [4/5] 启动情绪分析师...")
    print("✅ [5/5] 生成综合报告...")
    
    # WebSocket连接实时进度
    # ws://localhost:8000/ws/analysis/{task_id}
```

### 2. 定时任务

```python
# 每日收盘后自动分析持仓
async def daily_portfolio_analysis():
    portfolio = ["600519.SH", "000858.SZ", "300750.SZ"]
    
    for stock in portfolio:
        report = await analyze_stock(stock, "standard")
        
        # 发送通知
        if report['recommendation']['action'] == "卖出":
            send_alert(f"⚠️ {stock} 建议卖出")
```

### 3. 自动化交易信号

```python
async def generate_trade_signals(stock_code: str) -> dict:
    """生成交易信号"""
    
    report = await analyze_stock(stock_code, "standard")
    
    signals = {
        "action": report['recommendation']['action'],
        "entry_price": report['recommendation']['target_price'],
        "stop_loss": report['recommendation']['stop_loss'],
        "confidence": report['confidence_score']
    }
    
    return signals
```

---

## 🛡️ 错误处理

### 常见错误及处理

```python
try:
    report = await analyze_stock(stock_code, depth)
except requests.exceptions.ConnectionError:
    return "❌ 无法连接TradingAgents-CN服务，请检查是否已启动"
except requests.exceptions.Timeout:
    return "❌ 分析超时，建议降低分析深度或稍后重试"
except KeyError as e:
    return f"❌ 数据解析失败：{e}，可能是股票代码不存在"
except Exception as e:
    return f"❌ 未知错误：{e}"
```

---

## 📊 性能优化

### 1. 并发分析

```python
import asyncio

async def batch_analysis(stock_codes: list):
    """并发分析多只股票"""
    tasks = [analyze_stock(code, "quick") for code in stock_codes]
    reports = await asyncio.gather(*tasks)
    return reports
```

### 2. 结果缓存

```python
from datetime import datetime, timedelta
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_report(stock_code: str, report: dict):
    """缓存报告（24小时）"""
    key = f"report:{stock_code}:{datetime.now().strftime('%Y%m%d')}"
    redis_client.setex(key, timedelta(hours=24), json.dumps(report))

def get_cached_report(stock_code: str) -> dict:
    """获取缓存报告"""
    key = f"report:{stock_code}:{datetime.now().strftime('%Y%m%d')}"
    data = redis_client.get(key)
    return json.loads(data) if data else None
```

---

## 📚 完整示例

```python
# skills/stock-analyst/main.py

import re
import requests
from typing import Optional

class StockAnalyst:
    """OpenClaw股票分析技能"""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
    
    def parse_stock_code(self, user_input: str) -> Optional[str]:
        """解析用户输入的股票代码"""
        # 匹配6位数字
        match = re.search(r'\\b(\\d{6})\\b', user_input)
        if match:
            code = match.group(1)
            return f"{code}.SH" if code.startswith('6') else f"{code}.SZ"
        
        # 匹配完整代码
        match = re.search(r'\\b(\\d{6}\\.(SH|SZ|HK))\\b', user_input)
        return match.group(1) if match else None
    
    def determine_depth(self, user_input: str) -> str:
        """确定分析深度"""
        if "快速" in user_input or "简单" in user_input:
            return "quick"
        elif "深度" in user_input or "详细" in user_input:
            return "deep"
        return "standard"
    
    async def analyze(self, user_input: str) -> str:
        """分析股票"""
        stock_code = self.parse_stock_code(user_input)
        if not stock_code:
            return "❌ 无法识别股票代码"
        
        depth = self.determine_depth(user_input)
        
        try:
            response = requests.post(
                f"{self.api_url}/api/analyze",
                json={"stock": stock_code, "depth": depth},
                timeout=600
            )
            report = response.json()
            return self.format_report(report)
        except Exception as e:
            return f"❌ 分析失败: {e}"
    
    def format_report(self, report: dict) -> str:
        """格式化报告"""
        # 完整的Markdown格式化逻辑
        pass

# OpenClaw入口
analyst = StockAnalyst()

async def handle_user_input(input: str) -> str:
    return await analyst.analyze(input)
```

---

## 🎯 总结

通过以上集成，你可以在OpenClaw中：

1. ✅ 输入股票代码
2. ✅ AI自动调用TradingAgents-CN
3. ✅ 生成专业投研报告
4. ✅ 支持快速/标准/深度分析
5. ✅ 返回格式化的Markdown报告

**开始使用**：

```bash
# 1. 启动TradingAgents-CN
cd TradingAgents-CN
docker-compose up -d

# 2. 在OpenClaw中输入
"分析600519"

# 3. 等待报告生成
```

---

*集成文档版本：v1.0.0*  
*最后更新：2026-02-13*
