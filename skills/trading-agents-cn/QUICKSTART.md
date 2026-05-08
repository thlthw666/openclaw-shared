# TradingAgents-CN 快速上手指南

⚡ 3步启动你的AI投研团队

## 🎯 核心理念

> 输入股票代码 → AI团队协同分析 → 输出专业报告

**5个AI智能体协同工作**：
1. 技术分析师 📈 - K线、指标、趋势
2. 基本面分析师 📊 - 财报、估值、增长
3. 情绪分析师 📰 - 新闻、舆情、热度
4. 风险控制官 🛡️ - 回撤、波动、止损
5. 首席策略师 🎯 - 综合建议、评级

## 🚀 快速开始（5分钟）

### 方式A：Docker一键部署（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/hsliup/TradingAgents-CN.git
cd TradingAgents-CN

# 2. 配置API密钥
cp .env.example .env
nano .env

# 必填：
OPENAI_API_KEY=sk-xxxxx

# A股可选（推荐）：
TUSHARE_TOKEN=your_token

# 3. 启动
docker-compose up -d

# 4. 访问
打开浏览器：http://localhost:8000
```

**完成！** 🎉

### 方式B：Python本地运行

```bash
# 1. 克隆项目
git clone https://github.com/hsliup/TradingAgents-CN.git
cd TradingAgents-CN

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境
cp .env.example .env
# 编辑.env添加API密钥

# 4. 启动后端
cd backend
uvicorn main:app --reload

# 5. 启动前端（新终端）
cd frontend
npm install
npm run dev
```

### 方式C：Windows绿色版

1. 下载Release页面的Windows包
2. 解压
3. 双击`start.bat`
4. 自动打开浏览器

## 📋 使用流程

### 第1步：配置模型

进入"设置"页面：

```yaml
模型提供商: OpenAI
API密钥: sk-xxxxxxxxxxxxx
默认模型: gpt-4-turbo-preview
```

**省钱配置**：
- 技术分析 → `gpt-3.5-turbo` (便宜)
- 基本面 → `gpt-4` (需要深度理解)
- 情绪 → `gemini-1.5-flash` (快且便宜)
- 风险 → `gpt-3.5-turbo` (够用)
- 综合 → `claude-3.5-sonnet` (逻辑严密)

### 第2步：同步数据（A股必须）

点击"数据同步"：
- ✅ 获取最新行情
- ✅ 更新财务数据
- ✅ 同步新闻资讯

⚠️ **需要Tushare Token**：
1. 注册：https://tushare.pro/register
2. 获取Token：个人中心
3. 配置到`.env`

### 第3步：输入股票代码

**A股格式**：
- 沪市：`600519.SH`（贵州茅台）
- 深市：`000001.SZ`（平安银行）
- 创业板：`300750.SZ`（宁德时代）

**港股格式**：
- `00700.HK`（腾讯控股）
- `09988.HK`（阿里巴巴）

**美股格式**：
- `AAPL`（苹果）
- `TSLA`（特斯拉）

### 第4步：选择分析深度

**快速分析**（5分钟）：
- 技术+基本面
- 成本：~$0.1

**标准分析**（10分钟）：
- 全部5个智能体
- 成本：~$0.3

**深度分析**（20分钟）：
- 包含历史回测
- 成本：~$0.8

### 第5步：查看报告

报告包含：

```
📊 执行摘要
├─ 投资评级（买入/持有/卖出）
├─ 目标价位
└─ 核心逻辑（3-5条）

📈 技术分析
├─ 趋势判断
├─ 关键价位
└─ 技术指标

📊 基本面分析
├─ 财务健康度
├─ 估值指标
└─ 行业对比

📰 市场情绪
├─ 新闻热度
├─ 社交情绪
└─ 重大事件

🛡️ 风险评估
├─ 风险等级
├─ 最大回撤
└─ 止损建议

🎯 综合建议
├─ 最终决策
├─ 仓位比例
└─ 持有周期
```

### 第6步：导出报告

支持格式：
- 📄 PDF（打印）
- 📝 Word（编辑）
- 🌐 HTML（网页）
- 💾 JSON（程序）

## 💡 实战技巧

### 技巧1：模型组合策略

**推荐配置**：

| 任务 | 推荐模型 | 成本 | 理由 |
|------|----------|------|------|
| 技术分析 | gpt-3.5 | $ | 简单够用 |
| 基本面 | gpt-4 | $$$ | 需要深度理解 |
| 情绪 | gemini-flash | $ | 快速便宜 |
| 风险 | gpt-3.5 | $ | 计算为主 |
| 综合 | claude-3.5 | $$ | 逻辑严密 |

**成本对比**：
- 全用GPT-4：$1.5/次
- 混合配置：$0.4/次
- 全用便宜模型：$0.15/次

### 技巧2：数据更新频率

**推荐频率**：
- 盘中分析：15分钟同步
- 收盘分析：当天收盘后
- 周末分析：周五收盘后

**检查清单**：
- [ ] 最新交易日期正确？
- [ ] 财报最新季度？
- [ ] 新闻一周内？

### 技巧3：批量分析

```bash
# 分析沪深300
python scripts/batch_analyze.py --index CSI300

# 分析自选股
python scripts/batch_analyze.py --symbols my_stocks.txt

# 输出到Excel
python scripts/batch_analyze.py --symbols my_stocks.txt --output report.xlsx
```

### 技巧4：定时任务

```bash
# 每天收盘后自动分析
crontab -e

# A股收盘后（下午4点）
0 16 * * 1-5 cd /path/to/TradingAgents-CN && python scripts/daily_report.py
```

## ⚠️ 重要提示

### 必须人工复核

AI可能出错的地方：
- ❌ 财务指标计算错误
- ❌ 新闻理解偏差
- ❌ 趋势判断失误

**建议**：
- ✅ 验证财报数据
- ✅ 交叉验证消息
- ✅ 查看原始图表

### 不要盲目跟单

```
AI建议 ≠ 投资决策
```

**正确流程**：
```
AI报告 → 人工审核 → 补充判断 → 风险评估 → 最终决策
```

### 控制仓位和风险

**建议**：
- 单只股票 ≤ 20%仓位
- 设置止损（-10%~-15%）
- 分散投资（5-10只）
- 不要借钱炒股

## 🐛 常见问题

### Q1: Docker启动失败？

```bash
# 检查Docker运行
docker ps

# 查看日志
docker-compose logs

# 端口被占用？修改端口
# 编辑docker-compose.yml
ports:
  - "8001:8000"  # 改成8001
```

### Q2: API调用失败？

**检查清单**：
- [ ] API密钥正确？
- [ ] 余额充足？
- [ ] 网络能访问API？
- [ ] 模型名称拼写正确？

**测试API**：
```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

### Q3: Tushare数据获取失败？

**常见原因**：
- Token过期
- 请求频率超限（免费版120次/分）
- 接口升级

**解决**：
```python
# 测试Token
import tushare as ts
ts.set_token('your_token')
pro = ts.pro_api()
df = pro.daily(ts_code='600519.SH', start_date='20240101', end_date='20240131')
print(df.head())
```

### Q4: 报告生成太慢？

**加速方法**：
1. 使用更快的模型（Gemini Flash）
2. 启用Redis缓存
3. 减少智能体数量（快速模式）
4. 使用已同步的数据（跳过实时获取）

### Q5: 可以用国产模型吗？

**可以！** 配置自定义端点：

```bash
# .env配置
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_API_KEY=your_deepseek_key
```

**推荐国产模型**：
- DeepSeek（便宜，$0.001/1K tokens）
- 通义千问（免费额度大）
- 智谱ChatGLM（中文理解好）

### Q6: 能分析期货吗？

**当前不支持**，原因：
- 期货数据源不同
- 分析逻辑更复杂
- 风险控制更严格

**未来可能支持**，关注项目更新。

## 📚 学习资源

**官方文档**：
- GitHub: https://github.com/hsliup/TradingAgents-CN
- Wiki: 项目Wiki页面
- API文档: http://localhost:8000/docs

**社区**：
- 微信群：扫码入群
- GitHub Issues：提问和反馈
- GitHub Discussions：讨论和分享

**教程**：
- B站搜索"TradingAgents-CN"
- 知乎专栏
- 掘金文章

## 🎯 下一步

**进阶使用**：
1. 自定义智能体角色
2. 开发自己的分析策略
3. 集成更多数据源
4. API自动化调用

**贡献项目**：
1. Fork仓库
2. 提交Bug修复
3. 增加新功能
4. 完善文档

**保持更新**：
```bash
# 拉取最新代码
cd TradingAgents-CN
git pull origin main

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启服务
docker-compose restart
```

---

## 🚀 开始你的第一次分析

```bash
# 启动项目
docker-compose up -d

# 打开浏览器
http://localhost:8000

# 输入股票代码
600519.SH

# 点击"开始分析"

# 等待报告生成...

# 查看你的第一份AI投研报告！
```

**Good Luck! 投资顺利！** 📈

---

*创建时间：2026-02-13*  
*更新时间：定期更新*
