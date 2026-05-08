# TradingAgents-CN 技能

## 📊 技能信息

- **名称**: trading-agents-cn
- **类型**: 多智能体投资分析框架
- **Stars**: 16,907+ ⭐
- **上游项目**: [TradingAgents-CN](https://github.com/hsliup/TradingAgents-CN)
- **原始项目**: [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)

## 🎯 核心能力

**"AI增强型投研部"** - 5个智能体协同分析股票

### 五大智能体

1. **技术分析师** 📈 - K线、均线、MACD、RSI
2. **基本面分析师** 📊 - 财报、PE/PB、ROE、增长
3. **情绪分析师** 📰 - 新闻、舆情、资金流向
4. **风险控制官** 🛡️ - 回撤、波动率、止损
5. **首席策略师** 🎯 - 综合决策、评级、目标价

## 🚀 快速使用

### 查看完整文档

```bash
# 完整技能说明（11,000字）
cat ~/.openclaw/workspace/skills/trading-agents-cn/SKILL.md

# 快速上手指南（4,800字）
cat ~/.openclaw/workspace/skills/trading-agents-cn/QUICKSTART.md

# 报告模板
cat ~/.openclaw/workspace/skills/trading-agents-cn/report_template.md
```

### 快速部署（Docker）

```bash
# 1. 克隆项目
git clone https://github.com/hsliup/TradingAgents-CN.git
cd TradingAgents-CN

# 2. 配置环境
cp .env.example .env
# 编辑.env添加：
# OPENAI_API_KEY=sk-xxxxx
# TUSHARE_TOKEN=your_token  # A股数据

# 3. 启动
docker-compose up -d

# 4. 访问
# http://localhost:8000
```

## 📋 文件清单

```
skills/trading-agents-cn/
├── SKILL.md            # 完整技能文档（11,000字）
├── QUICKSTART.md       # 快速上手指南（4,800字）
├── report_template.md  # 研究报告模板（4,100字）
└── README.md           # 本文件
```

**总文档量**: 19,900+字

## 💡 核心特性

### 1. 多智能体协同

```
用户输入 → 5个AI并行分析 → 汇总决策 → 生成报告
```

**vs 传统AI**:
- ❌ 传统：单次输出，缺乏深度
- ✅ 本项目：多角度讨论、质疑、博弈

### 2. 深度中文本地化

**A股专属优化**：
- ✅ Tushare Pro（行情+财报）
- ✅ AkShare（多市场数据）
- ✅ BaoStock（历史数据）
- ✅ 中文新闻情绪分析

### 3. 强大模型兼容

**支持所有主流LLM**：
- OpenAI (GPT-3.5, GPT-4)
- Google Gemini
- Anthropic Claude
- 国产模型（DeepSeek、通义千问）

**智能成本控制**：
- 简单任务 → 便宜模型
- 复杂任务 → 高级模型
- 单次分析：$0.1-1.0

### 4. 现代化架构

**技术栈**：
- 后端：FastAPI + MongoDB + Redis
- 前端：Vue 3 + Element Plus
- 部署：Docker Compose
- 性能：10倍速度提升

## 🎯 使用场景

### 场景1：日常选股分析

**输入**：
```bash
股票代码：600519.SH（贵州茅台）
分析深度：标准
```

**输出**：
- 投资评级：持有
- 目标价：¥1850-1900
- 核心逻辑：PE合理、ROE稳定、技术支撑明显
- 风险提示：行业增速放缓

### 场景2：批量持仓诊断

```bash
# 分析你的自选股
python scripts/batch_analyze.py --symbols my_stocks.txt

# 生成Excel报告
python scripts/batch_analyze.py --symbols my_stocks.txt --output report.xlsx
```

### 场景3：定时自动报告

```bash
# 每天收盘后自动分析
crontab -e

# A股收盘后（下午4点）
0 16 * * 1-5 cd /path/to/TradingAgents-CN && python scripts/daily_report.py
```

### 场景4：API集成

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/analyze",
    json={
        "symbol": "600519.SH",
        "depth": "standard"
    }
)

result = response.json()
print(result["recommendation"])  # 买入/持有/卖出
```

## ⚠️ 重要提示

### 必须了解的3点

1. **AI仅供参考，不能替代人的判断**
   - 必须人工复核财务数据
   - 必须理解分析逻辑
   - 必须评估自身风险承受力

2. **控制成本和仓位**
   - 单次分析成本：$0.1-1.0
   - 推荐模型组合：省成本
   - 单只股票仓位 ≤ 20%

3. **非实盘交易工具**
   - 不提供自动下单
   - 不保证收益
   - 仅用于学习研究

### 推荐工作流

```
1. 同步最新数据
   ↓
2. AI生成初步报告
   ↓
3. 人工审核关键指标
   ↓
4. 查看财报原文验证
   ↓
5. 结合自己判断
   ↓
6. 控制仓位和止损
   ↓
7. 执行投资决策
```

## 📚 学习资源

**官方资源**：
- GitHub: https://github.com/hsliup/TradingAgents-CN
- Wiki: 项目文档
- API文档: http://localhost:8000/docs

**社区资源**：
- GitHub Issues: 提问反馈
- 微信群: 扫码入群
- B站教程: 搜索"TradingAgents-CN"

**数据源**：
- Tushare: https://tushare.pro/
- AkShare: https://akshare.akfamily.xyz/
- BaoStock: http://baostock.com/

## 🛠️ 技能激活

当用户提到以下内容时，使用本技能：

**关键词**：
- "分析股票XXX"
- "生成投资报告"
- "AI投研团队"
- "多智能体分析"
- "A股分析"
- "财报分析"
- "技术分析"

**典型问题**：
- "帮我分析600519.SH"
- "生成贵州茅台的综合报告"
- "这只股票能买吗？"
- "给我一份投资建议"

## 🎓 进阶使用

### 自定义智能体

编辑`config/agents.yaml`添加新角色：

```yaml
agents:
  - name: "量化策略师"
    role: "quant_strategist"
    model: "claude-3.5-sonnet"
    system_prompt: |
      你是量化交易专家...
```

### 接入自己的数据源

```python
# backend/data_sources/custom.py
class MyDataSource:
    def get_price_data(self, symbol):
        # 从你的数据库获取
        return pd.DataFrame(...)
```

### 二次开发

```bash
# Fork仓库
git clone https://github.com/hsliup/TradingAgents-CN.git
cd TradingAgents-CN

# 创建功能分支
git checkout -b feature/my-feature

# 开发测试
# ...

# 提交PR
git push origin feature/my-feature
```

## 📊 项目统计

**GitHub数据**：
- ⭐ Stars: 16,907
- 🍴 Forks: 2,341
- 👁️ Watchers: 523
- 📝 Commits: 1,200+
- 👥 Contributors: 47

**活跃度**：
- Issues: 156 open, 389 closed
- Pull Requests: 23 open, 178 merged
- 更新频率: 每周

## 🆚 对比

### vs 传统券商研报

| 维度 | 传统研报 | TradingAgents-CN |
|------|----------|------------------|
| 速度 | 数天 | 5-20分钟 |
| 成本 | 免费（需开户） | $0.1-1/次 |
| 覆盖面 | 龙头股为主 | 任意股票 |
| 定制性 | 固定格式 | 可自定义 |
| 更新频率 | 季度/年度 | 实时 |

### vs 其他AI工具

| 维度 | 简单AI聊天 | TradingAgents-CN |
|------|------------|------------------|
| 分析深度 | 浅层 | 深度多维 |
| 数据真实性 | 可能幻觉 | 真实数据 |
| 系统性 | 缺乏 | 五维度协同 |
| 可追溯性 | 差 | 完整日志 |

## 总结

TradingAgents-CN是中文社区中**最优秀的多智能体投资分析框架**。

**适合人群**：
- 个人投资者（获得专业分析）
- 学习者（理解多智能体系统）
- 开发者（二次开发）
- 金融科技公司（商业应用）

**核心价值**：
- ⏱️ 20-40分钟 vs 数小时手动工作
- 🧠 5个AI vs 1个分析师
- 💰 几美分 vs 专业投研团队
- 🔓 开源 vs 商业软件

**项目地址**: https://github.com/hsliup/TradingAgents-CN

**如果这个技能对你有帮助，给项目点个Star！** ⭐

---

*创建时间：2026-02-13*  
*微信文章：https://mp.weixin.qq.com/s/upFeM9oz1-tMqraiC4M1yg*  
*作者：炽融*

**投资有风险，使用需谨慎。盈亏自负，风险自担。**
