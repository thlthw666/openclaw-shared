# 股票分析器使用指南

## 🚀 快速开始

### 立即试用（无需数据）

```bash
cd ~/.openclaw/workspace/skills/trading-agents-cn
python3 stock_analyzer.py 600519.SH
```

**输出**: 多智能体分析框架演示（等待数据接入）

## 📋 功能说明

### 5个AI智能体

1. **技术分析师** 📈
   - K线形态分析
   - 技术指标计算
   - 趋势判断
   - 关键价位识别

2. **基本面分析师** 📊
   - 财务报表分析
   - 估值指标计算
   - 成长性评估
   - 行业对比

3. **情绪分析师** 📰
   - 新闻舆情监控
   - 社交媒体分析
   - 资金流向追踪
   - 市场情绪判断

4. **风险控制官** 🛡️
   - 风险等级评估
   - 波动率分析
   - 最大回撤计算
   - 止损建议

5. **首席策略师** 🎯
   - 综合所有分析
   - 给出投资评级
   - 建议目标价位
   - 操作建议

## 🔌 数据接入配置

### 步骤1：注册Tushare账号

1. 访问: https://tushare.pro/register
2. 注册并登录
3. 进入"个人中心"
4. 复制"接口TOKEN"

### 步骤2：安装依赖

```bash
pip install tushare akshare pandas numpy
```

### 步骤3：配置环境变量

```bash
# 临时配置（当前终端有效）
export TUSHARE_TOKEN=your_token_here

# 永久配置（添加到 ~/.bashrc）
echo 'export TUSHARE_TOKEN=your_token_here' >> ~/.bashrc
source ~/.bashrc
```

### 步骤4：升级分析器（完整版）

当前版本是**框架演示版**，仅展示架构。

要获得真实数据分析，你需要：

#### 方式A：使用TradingAgents-CN完整版

```bash
# 1. 克隆项目
git clone https://github.com/hsliup/TradingAgents-CN.git
cd TradingAgents-CN

# 2. 配置环境
cp .env.example .env
nano .env  # 添加API密钥和Tushare Token

# 3. Docker启动
docker-compose up -d

# 4. 访问Web界面
# http://localhost:8000
```

#### 方式B：手动集成数据API

编辑 `stock_analyzer.py`，在每个智能体方法中添加：

```python
import tushare as ts

def technical_analysis(self) -> Dict:
    # 获取行情数据
    ts.set_token(os.getenv('TUSHARE_TOKEN'))
    pro = ts.pro_api()
    df = pro.daily(ts_code=self.symbol, 
                   start_date='20240101', 
                   end_date='20240131')
    
    # 计算技术指标
    # ...
```

## 💡 使用示例

### 示例1：基础使用

```bash
python3 stock_analyzer.py 600519.SH
```

### 示例2：保存报告

```bash
python3 stock_analyzer.py 600519.SH
# 提示时输入 y
```

### 示例3：批量分析

```bash
#!/bin/bash
for stock in 600519.SH 000001.SZ 300750.SZ; do
    echo "分析 $stock..."
    python3 stock_analyzer.py $stock
done
```

### 示例4：定时分析

```bash
# 每天收盘后自动分析
crontab -e

# 添加定时任务（A股收盘后16:00）
0 16 * * 1-5 cd ~/.openclaw/workspace/skills/trading-agents-cn && python3 stock_analyzer.py 600519.SH
```

## 📊 股票代码格式

### A股

- **沪市**: `600519.SH` (贵州茅台)
- **深市**: `000001.SZ` (平安银行)
- **创业板**: `300750.SZ` (宁德时代)
- **科创板**: `688001.SH` (华兴源创)

### 港股

- **腾讯**: `00700.HK`
- **阿里**: `09988.HK`
- **小米**: `01810.HK`

### 美股

- **苹果**: `AAPL`
- **特斯拉**: `TSLA`
- **英伟达**: `NVDA`

## 🔧 自定义扩展

### 添加新智能体

编辑 `stock_analyzer.py`，添加新方法：

```python
def macro_analyst(self) -> Dict:
    """宏观分析师"""
    return {
        "agent": "宏观分析师",
        "role": "🌐",
        "analysis": """
## 宏观经济分析
- 货币政策影响
- 行业政策解读
- 国际形势评估
        """,
        "status": "就绪"
    }
```

然后在 `generate_report()` 中调用：

```python
agents = [
    self.technical_analysis(),
    self.fundamental_analysis(),
    self.sentiment_analysis(),
    self.risk_assessment(),
    self.macro_analyst()  # 新增
]
```

### 接入LLM增强

使用OpenAI API为分析添加AI理解：

```python
import openai

def ai_enhance_analysis(self, text: str) -> str:
    """使用GPT增强分析"""
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{
            "role": "system",
            "content": "你是专业的股票分析师"
        }, {
            "role": "user",
            "content": f"分析以下数据：\n{text}"
        }]
    )
    return response.choices[0].message.content
```

## ⚠️ 重要提示

### 免责声明

1. **本工具仅供学习研究使用**
2. **不构成任何投资建议**
3. **不保证收益，不承担损失**
4. **投资有风险，入市需谨慎**
5. **盈亏自负，风险自担**

### 使用建议

1. **数据验证**: 必须人工复核关键数据
2. **多方印证**: 交叉验证多个数据源
3. **风险控制**: 设置止损，控制仓位
4. **理性决策**: 不要盲目跟随任何建议

## 🆚 与完整版对比

| 功能 | 当前版本 | TradingAgents-CN完整版 |
|------|----------|----------------------|
| 多智能体架构 | ✅ | ✅ |
| 实时数据 | ❌ (需手动接入) | ✅ |
| Web界面 | ❌ | ✅ (Vue3) |
| AI增强 | ❌ (可手动添加) | ✅ (GPT-4/Claude) |
| 报告导出 | ✅ (Markdown) | ✅ (PDF/Word/HTML) |
| 批量分析 | ✅ (脚本) | ✅ (内置) |
| API调用 | ❌ | ✅ (RESTful) |

## 📚 进阶资源

**学习路径**：
1. 理解多智能体架构
2. 学习数据接入（Tushare/AkShare）
3. 集成LLM增强分析
4. 部署完整TradingAgents-CN
5. 二次开发定制功能

**参考文档**：
- TradingAgents-CN完整文档: `SKILL.md`
- 快速开始: `QUICKSTART.md`
- 报告模板: `report_template.md`

**官方资源**：
- GitHub: https://github.com/hsliup/TradingAgents-CN
- Tushare文档: https://tushare.pro/document/2
- AkShare文档: https://akshare.akfamily.xyz/

## 🚀 下一步

### 立即可做

1. ✅ 运行框架了解架构
2. ✅ 查看生成的报告结构
3. ✅ 修改代码自定义智能体

### 需要配置

1. ⏳ 注册Tushare获取Token
2. ⏳ 安装数据依赖库
3. ⏳ 接入真实行情数据

### 进阶使用

1. 🎯 部署TradingAgents-CN完整版
2. 🎯 集成OpenAI/Claude增强
3. 🎯 开发自动交易策略（学习用）

---

**开始你的AI投研之旅！** 📈

*创建时间：2026-02-13*
