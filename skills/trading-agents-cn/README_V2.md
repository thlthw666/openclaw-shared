# 🎉 投资分析系统使用指南

## 📊 当前状态

✅ **V2.0 已完成**
- 决策仪表盘格式
- 交易纪律检查
- 综合评分机制
- 批量分析功能
- 数据获取模块（已创建）

## 🚀 快速开始

### 方式1: 使用V2.0（推荐）

```bash
cd ~/.openclaw/workspace/skills/trading-agents-cn

# 单股分析
python3 stock_analyzer_v2.py 600519.SH

# 批量分析
python3 stock_analyzer_v2.py --batch test_stocks.txt
```

**输出格式**:
```
🟡 贵州茅台 (600519.SH)
📊 综合评分: 78/100 | 评级: 增持

💡 一句话结论: 观望为主，等待回调

📍 关键点位:
- 买入: ¥1700 | 止损: ¥1649 | 目标: ¥1813

✅ 操作检查清单:
✅ 趋势: 多头排列
⚠️ 乖离率: 4.71%，注意风险
```

### 方式2: 接入真实数据

#### 安装AkShare（免费）

```bash
pip install akshare pandas
```

#### 修改stock_analyzer_v2.py

```python
# 在文件开头添加
from data_fetcher import DataFetcher

# 在_get_analysis_data()方法中
def _get_analysis_data(self):
    fetcher = DataFetcher()
    real_data = fetcher.get_stock_data(self.symbol)
    
    # 使用真实数据
    return {
        'current_price': real_data['quote']['current_price'],
        'ma5': real_data['technical']['ma5'],
        # ... 其他数据
    }
```

#### 运行

```bash
python3 stock_analyzer_v2.py 600519.SH
# 现在使用真实数据！
```

### 方式3: 使用daily_stock_analysis完整版

**优势**: Web界面 + 自动推送 + GitHub Actions

```bash
# 克隆项目
git clone https://github.com/ZhuLinsen/daily_stock_analysis.git
cd daily_stock_analysis

# 配置
cp .env.example .env
# 编辑.env添加API密钥

# Docker启动
docker-compose up -d

# 访问
http://localhost:8000
```

## 📋 核心文件说明

```
skills/trading-agents-cn/
├── stock_analyzer_v2.py      # V2.0主程序（可直接运行）
├── trading_discipline.py     # 交易纪律检查
├── dashboard_generator.py    # 决策仪表盘
├── data_fetcher.py           # 数据获取（新增）
├── COMPARISON.md             # 项目对比分析
├── UPGRADE_V2.0.md           # 升级报告
└── USAGE.md                  # 本文件
```

## 🎯 核心功能

### 1. 决策仪表盘
- **一句话结论**: 核心投资逻辑
- **关键点位**: 买入/止损/目标价
- **检查清单**: ✅/⚠️/❌ 标记
- **综合评分**: 0-100分量化

### 2. 交易纪律
- **乖离率检查**: >5%警告追高
- **趋势验证**: MA多头排列
- **止损计算**: 支撑位-3%
- **目标价**: 风险收益比2:1

### 3. 评级系统
- 🟢 80-100: **买入**
- 🟡 65-79: **增持**
- ⚪ 50-64: **观望**
- 🟠 35-49: **减持**
- 🔴 0-34: **卖出**

## ⚠️ 重要提示

### 当前版本限制

**V2.0使用模拟数据**:
- ✅ 决策仪表盘格式完成
- ✅ 交易纪律检查完成
- ⚠️ 需要手动接入真实数据

**要获得真实分析**:
1. 安装 `pip install akshare pandas`
2. 或配置Tushare Token
3. 或使用daily_stock_analysis完整版

### 免责声明

⚠️ **本工具仅供学习研究使用**
- 不构成投资建议
- 不保证收益
- 盈亏自负，风险自担
- 投资有风险，入市需谨慎

## 💡 常见问题

### Q: 如何接入真实数据？

**A**: 3种方式
1. **最简单**: 安装AkShare（免费）
2. **更完整**: 配置Tushare Token
3. **最强大**: 部署daily_stock_analysis

### Q: 评分如何计算？

**A**: 综合评分公式
```
基础分 = 技术*0.3 + 基本面*0.3 + 情绪*0.2 + 风险*0.2
趋势奖惩 = 多头+5 / 空头-10
乖离奖惩 = <3%+5 / >5%-10
最终分 = 基础分 + 奖惩（0-100）
```

### Q: 批量分析如何用？

**A**: 创建股票列表文件
```bash
echo "600519.SH
000001.SZ
300750.SZ" > my_stocks.txt

python3 stock_analyzer_v2.py --batch my_stocks.txt
```

### Q: 可以自定义规则吗？

**A**: 可以！编辑`trading_discipline.py`

例如修改乖离率阈值：
```python
def check_deviation_rate(current_price, ma20):
    deviation = (current_price - ma20) / ma20 * 100
    
    if abs(deviation) <= 2:  # 改为2%
        status = '✅'
```

## 📚 深入学习

### 详细文档

1. **COMPARISON.md** (7,600字)
   - daily_stock_analysis深度对比
   - 功能优劣势分析
   - 实施建议

2. **UPGRADE_V2.0.md** (7,500字)
   - 升级过程详解
   - 性能提升数据
   - 技术实现细节

### 相关资源

- **TradingAgents-CN**: https://github.com/hsliup/TradingAgents-CN
- **daily_stock_analysis**: https://github.com/ZhuLinsen/daily_stock_analysis
- **AkShare文档**: https://akshare.akfamily.xyz/
- **Tushare文档**: https://tushare.pro/document/2

## 🎯 下一步

### 立即可做

1. ✅ 试用V2.0决策仪表盘格式
2. ✅ 测试交易纪律检查
3. ✅ 体验批量分析

### 需要配置

1. ⏳ 安装AkShare获取真实数据
2. ⏳ 配置Tushare Token（可选）
3. ⏳ 设置飞书/企微推送（可选）

### 高级使用

1. 🎯 部署daily_stock_analysis完整版
2. 🎯 GitHub Actions自动化
3. 🎯 大盘复盘功能

---

## 🆚 对比总结

| 维度 | V1.0 | V2.0 | daily_stock完整版 |
|------|------|------|------------------|
| 输出格式 | 冗长 | 简洁仪表盘 ⭐ | 简洁仪表盘 ⭐ |
| 交易纪律 | ❌ | ✅ ⭐ | ✅ ⭐ |
| 真实数据 | ❌ | 需配置 | ✅ ⭐ |
| 推送通知 | ❌ | 待实施 | ✅ ⭐ |
| Web界面 | ❌ | ❌ | ✅ ⭐ |
| 自动化 | ❌ | 待实施 | ✅ ⭐ |
| 部署难度 | 简单 | 简单 | 中等 |

---

**🎊 开始你的AI投研之旅！** 📈

*最后更新: 2026-02-13*
