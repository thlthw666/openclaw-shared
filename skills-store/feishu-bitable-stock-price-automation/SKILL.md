---
name: "feishu-bitable-stock-price-automation"
description: "飞书多维表格股票投资复盘仪表盘的完善与自动化实现。当用户需要：完善飞书多维表格、增加股票追踪字段、实现股票价格自动更新、设置定时任务自动同步数据、优化多维表格视图布局、从外部API获取数据并写入飞书、配置飞书机器人权限、创建股票投资复盘系统、港股实时行情追踪、或任何涉及'飞书表格自动化'、'股票数据同步'、'定时更新价格'、'多维表格API'、'新浪财经API'、'crontab定时任务'的场景时使用此技能。即使用户只是说'帮我完善这个表格'或'让数据自动更新'，也应触发此技能。"
metadata: { "openclaw": { "emoji": "📊" } }
---

# 飞书多维表格股票投资复盘仪表盘完善与自动化

帮助你完善飞书多维表格的股票投资复盘系统，增加关键追踪字段，并实现股票价格自动更新，保持界面整洁清晰的同时提供丰富的数据维度。

## 何时使用此技能

- 需要完善飞书多维表格，增加股票持仓追踪、风险管理、仓位分析等字段
- 希望实现股票价格自动更新，无需手动维护
- 需要从外部API（如新浪财经）获取实时数据并同步到飞书表格
- 想要优化多维表格视图，实现"内容丰富但显示整洁"的效果
- 需要配置定时任务自动执行数据同步
- 遇到飞书API权限问题需要排查解决

## 步骤

### 1. 分析现有表格结构并识别改进点

首先通过飞书API获取表格的完整结构，识别现有字段和缺失的关键维度。

**为什么重要**：只有充分理解现有结构，才能提出针对性的改进方案，避免重复或冲突。

```python
import requests

def get_table_structure(app_id, table_id, token):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_id}/tables/{table_id}/fields"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response.json()
```

### 2. 设计新增字段方案

根据股票投资复盘的实际需求，设计分层清晰的字段结构：

**持仓追踪层**：
- 当前价格（数字）- 实时行情
- 当前市值（公式）- 自动计算
- 浮动盈亏（公式）- 自动计算
- 持仓天数（数字）- 追踪持有时间

**风险管理层**：
- 止损价（数字）- 风险控制
- 止盈价（数字）- 风险控制
- 风险收益比（公式）- 自动计算

**仓位管理层**：
- 总本金（数字）- 计算持仓占比基数
- 持仓占比（公式）- 自动计算

**交易分析层**：
- 买入理由（文本）- 记录决策逻辑
- 卖出理由（文本）- 记录决策逻辑
- 交易类型（单选）- 长线/波段/短差
- 操作方向（单选）- 做多/做空

**市场分类层**：
- 市场板块（单选）- 港股/A股/美股
- 行业板块（单选）- 科技/消费/医药等
- 市值规模（单选）- 大盘/中盘/小盘

**基准对比层**：
- 同期基准涨跌幅（数字）- 对比大盘
- 相对强弱（公式）- 自动计算

**为什么这样设计**：分层结构让字段逻辑清晰，便于后续创建专用视图。公式字段能自动计算的就不需要手动录入，减少维护成本。

### 3. 通过API创建新字段

使用飞书多维表格API批量创建字段。注意飞书API无法创建公式字段，公式字段需要在界面手动配置。

```python
def create_field(app_id, table_id, token, field_name, field_type):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_id}/tables/{table_id}/fields"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "field_name": field_name,
        "type": field_type  # 1=文本, 2=数字, 7=复选框
    }
    response = requests.post(url, headers=headers, json=payload)
    return response.json()

# 批量创建
fields_to_create = [
    {"field_name": "当前价格", "type": 2},
    {"field_name": "止损价", "type": 2},
    {"field_name": "止盈价", "type": 2},
    {"field_name": "总本金", "type": 2},
    {"field_name": "持仓天数", "type": 2},
    {"field_name": "买入理由", "type": 1},
    {"field_name": "卖出理由", "type": 1},
    {"field_name": "同期基准涨跌幅", "type": 2},
    {"field_name": "需要关注", "type": 7}
]

for field in fields_to_create:
    create_field(app_id, table_id, token, field["field_name"], field["type"])
```

### 4. 创建专用视图实现整洁显示

创建多个专用视图，每个视图只显示相关字段，避免单一视图字段过多导致混乱。

**为什么需要多视图**：不同场景关注的字段不同。持仓追踪关注实时盈亏，风险管理关注止损止盈，快速录入只需要必填项。分视图让每个场景都清晰高效。

```python
def create_view(app_id, table_id, token, view_name, view_type="grid"):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_id}/tables/{table_id}/views"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "view_name": view_name,
        "view_type": view_type
    }
    response = requests.post(url, headers=headers, json=payload)
    return response.json()

# 创建三个专用视图
create_view(app_id, table_id, token, "📊 持仓追踪")
create_view(app_id, table_id, token, "🛡️ 风险管理")
create_view(app_id, table_id, token, "📝 快速录入")
```

**视图字段配置建议**：

- **📊 持仓追踪视图**：股票信息、买入数据、当前价格、浮动盈亏、持仓天数
- **🛡️ 风险管理视图**：股票信息、止损止盈、交易信号（SMC状态、暗盘资金等）
- **📝 快速录入视图**：股票基本信息、买入数据、交易信号、买入理由

### 5. 实现股票价格自动更新

使用新浪财经API获取港股实时价格，并通过飞书API更新到表格。

**为什么选择新浪API**：免费、无需认证、港股全覆盖、响应快速。相比MiniQMT，新浪API不需要本地环境，更适合服务器端自动化。

完整脚本见 `scripts/qmt_to_feishu.py`（关键代码如下）：

```python
import requests
from datetime import datetime

# 新浪财经API获取港股实时价格
def get_hk_stock_price(stock_code):
    """
    获取港股实时价格
    stock_code: 5位数字代码，如 "00700"
    返回: 当前价格（float）
    """
    url = f"https://hq.sinajs.cn/list=hk{stock_code}"
    response = requests.get(url, timeout=10)
    response.encoding = 'gbk'
    data = response.text.split(',')
    return float(data[6])  # 第7个字段是当前价格

# 获取飞书tenant_access_token
def get_tenant_access_token(app_id, app_secret):
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {"app_id": app_id, "app_secret": app_secret}
    response = requests.post(url, json=payload)
    return response.json()["tenant_access_token"]

# 获取表格所有记录
def get_all_records(app_id, table_id, token):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_id}/tables/{table_id}/records"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"page_size": 500}
    response = requests.get(url, headers=headers, params=params)
    return response.json()["data"]["items"]

# 更新单条记录
def update_record(app_id, table_id, token, record_id, current_price):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_id}/tables/{table_id}/records/{record_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"fields": {"当前价格": current_price}}
    response = requests.put(url, headers=headers, json=payload)
    return response.json()

# 主流程
def main():
    APP_ID = "cli_a90f0d73447bdcb3"
    APP_SECRET = "[你的APP_SECRET]"
    TABLE_ID = "blkLOWun25HVMd32"
    
    token = get_tenant_access_token(APP_ID, APP_SECRET)
    records = get_all_records(APP_ID, TABLE_ID, token)
    
    for record in records:
        fields = record['fields']
        # 只更新持仓中的股票
        if fields.get('交易状态') == '持仓中':
            stock_code = fields['股票代码']
            stock_name = fields['股票名称']
            
            try:
                current_price = get_hk_stock_price(stock_code)
                update_record(APP_ID, TABLE_ID, token, record['record_id'], current_price)
                print(f"✅ {stock_name}({stock_code}): {current_price}")
            except Exception as e:
                print(f"❌ {stock_name}({stock_code}): {e}")

if __name__ == "__main__":
    main()
```

### 6. 配置定时任务自动执行

使用crontab设置定时任务，每小时自动更新一次价格。

**为什么每小时更新**：港股交易时间有限，每小时更新既能保持数据新鲜度，又不会对API造成过大压力。

```bash
# 编辑crontab
crontab -e

# 添加定时任务（每小时第0分钟执行）
0 * * * * cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/qmt_to_feishu.py >> logs/price_update.log 2>&1
```

**验证定时任务**：
```bash
# 查看已设置的定时任务
crontab -l

# 手动执行测试
python3 /root/.openclaw/workspace-stock-analyst-agent/scripts/qmt_to_feishu.py

# 查看执行日志
tail -f /root/.openclaw/workspace-stock-analyst-agent/logs/price_update.log
```

### 7. 配置飞书机器人权限

机器人必须被授予表格的"可编辑"权限才能更新数据。

**为什么需要授权**：飞书的权限模型要求机器人必须被明确授予表格访问权限，否则API调用会返回403错误。

**授权步骤**：
1. 打开飞书多维表格
2. 点击右上角「···」或「分享」按钮
3. 搜索机器人App ID（如 `cli_a90f0d73447bdcb3`）
4. 选择机器人并授予「可编辑」权限
5. 保存

**验证权限**：授权后立即执行一次更新脚本，检查是否成功。

## 陷阱与解决方案

### ❌ 陷阱1：飞书API无法创建公式字段

**问题**：尝试通过API创建公式字段（如"浮动盈亏=当前市值-投入资金"）时，API返回错误或创建失败。

**原因**：飞书多维表格API目前不支持通过API创建公式字段，只能创建基础字段类型（文本、数字、单选、复选等）。

**✅ 解决方案**：
- 通过API创建数字字段作为占位符
- 在飞书界面手动将字段类型改为公式，并配置公式表达式
- 或者在脚本中直接计算结果并写入数字字段（放弃公式的实时计算特性）

### ❌ 陷阱2：机器人权限不足导致403错误

**问题**：执行更新脚本时返回 `{"code":99991663,"msg":"permission denied"}`

**原因**：机器人应用没有被授予表格的编辑权限。

**✅ 解决方案**：
1. 打开表格 → 分享 → 添加机器人 → 授予"可编辑"权限
2. 确认App ID正确（`cli_a90f0d73447bdcb3`）
3. 授权后立即重新执行脚本验证

### ❌ 陷阱3：新浪API返回数据格式不一致

**问题**：部分股票代码返回的数据字段位置不同，导致价格提取错误。

**原因**：新浪API对不同市场的股票返回格式略有差异。

**✅ 解决方案**：
```python
def get_hk_stock_price(stock_code):
    url = f"https://hq.sinajs.cn/list=hk{stock_code}"
    response = requests.get(url, timeout=10)
    response.encoding = 'gbk'
    data = response.text.split(',')
    
    # 港股格式：第7个字段（索引6）是当前价
    # 如果数据异常，返回None而不是抛出异常
    try:
        return float(data[6]) if len(data) > 6 else None
    except (ValueError, IndexError):
        return None
```

### ❌ 陷阱4：定时任务路径问题

**问题**：crontab执行时找不到脚本或日志目录。

**原因**：crontab的工作目录不是脚本所在目录，相对路径会失效。

**✅ 解决方案**：
- 在crontab中使用 `cd` 切换到脚本目录
- 使用绝对路径指定脚本和日志文件
```bash
0 * * * * cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/qmt_to_feishu.py >> logs/price_update.log 2>&1
```

### ❌ 陷阱5：过度追求自动化导致表格复杂度爆炸

**问题**：想要自动化所有字段，导致表格字段过多、公式嵌套复杂、维护困难。

**原因**：并非所有字段都适合自动化，有些字段（如买入理由、卖出理由）需要人工判断。

**✅ 解决方案**：
- 明确区分"可自动化"和"需手动录入"的字段
- 可自动化：当前价格、持仓天数、浮动盈亏（通过API或公式）
- 需手动录入：买入理由、卖出理由、止损止盈价（需要人工决策）
- 通过专用视图分离不同场景，避免单一视图字段过多

### ❌ 陷阱6：忘记处理已清仓股票

**问题**：脚本更新所有记录的价格，包括已清仓的股票，导致无意义的API调用。

**原因**：没有筛选"交易状态"字段。

**✅ 解决方案**：
```python
for record in records:
    fields = record['fields']
    # 只更新持仓中的股票
    if fields.get('交易状态') == '持仓中':
        # 执行更新逻辑
```

## 关键代码与配置

### 完整自动化更新脚本

见 `scripts/qmt_to_feishu.py`（已在步骤5中展示核心代码）

### 飞书API认证配置

```python
# 配置文件或环境变量
APP_ID = "cli_a90f0d73447bdcb3"
APP_SECRET = "[你的APP_SECRET]"  # 从飞书开放平台获取
TABLE_ID = "blkLOWun25HVMd32"   # 从表格URL中提取
```

### 新浪财经API港股代码格式

```python
# 港股代码格式：hk + 5位数字
# 示例：
# 腾讯控股 00700 → hk00700
# 阿里巴巴 09988 → hk09988
# 美团 03690 → hk03690

url = f"https://hq.sinajs.cn/list=hk{stock_code}"
```

### Crontab定时任务配置

```bash
# 每小时执行一次
0 * * * * cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/qmt_to_feishu.py >> logs/price_update.log 2>&1

# 每天9:30和15:00执行（港股开盘和收盘）
30 9 * * 1-5 cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/qmt_to_feishu.py >> logs/price_update.log 2>&1
0 15 * * 1-5 cd /root/.openclaw/workspace-stock-analyst-agent && python3 scripts/qmt_to_feishu.py >> logs/price_update.log 2>&1
```

## 环境与前置条件

### 必需环境
- Python 3.6+
- `requests` 库：`pip install requests`
- Linux服务器（用于crontab定时任务）
- 飞书开放平台应用（需要App ID和App Secret）

### 飞书权限配置
- 机器人应用需要开通"多维表格"权限
- 机器人需要被授予目标表格的"可编辑"权限

### 网络要求
- 能够访问新浪财经API（`https://hq.sinajs.cn`）
- 能够访问飞书开放平台API（`https://open.feishu.cn`）

### 可选依赖
- 如果使用MiniQMT替代新浪API，需要Windows环境和QMT客户端

## 配套文件

- `scripts/qmt_to_feishu.py` — 股票价格自动更新脚本，从新浪财经API获取港股实时价格并同步到飞书多维表格

## Companion files

- `scripts/update_stock_prices_to_feishu.py` — automation script
- `references/feishu-bitable-api-reference.md` — reference documentation
- `references/sina-finance-api-reference.md` — reference documentation