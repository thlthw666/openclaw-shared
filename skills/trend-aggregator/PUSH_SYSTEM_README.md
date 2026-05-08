# TrendRadar Push System - 完整推送给引擎

## 概述

这是基于TrendRadar核心理念重新设计的智能推送系统，完全复刻了TrendRadar的三种推送模式和核心功能。

## 核心特性

### 🎯 三种推送模式

#### 1. 当日汇总 (Daily)
- **推送频率**: 按天推送（默认每天8点）
- **内容范围**: 24小时内的热点趋势
- **推送条数**: 10-50条精选内容
- **适用场景**: 每日热点概览，适合通勤时间阅读

#### 2. 当前榜单 (Current) 
- **推送频率**: 按小时推送（默认每小时）
- **内容范围**: 1小时内的实时热点
- **推送条数**: 5-20条最新内容
- **适用场景**: 实时追踪热点，适合即时了解动态

#### 3. 增量监控 (Incremental)
- **推送频率**: 按需推送（默认每30分钟检查）
- **内容范围**: 30分钟内的新发现热点
- **推送条数**: 1-15条新增内容
- **适用场景**: 避免信息轰炸，只推送真正的新内容

### 🔍 智能关键词过滤

支持复杂语法规则：

```yaml
keywords:
  patterns:
    - "人工智能 科技"           # 普通关键词 - OR逻辑
    - "+腾讯"                  # 必须包含 - AND逻辑    
    - "-广告"                  # 排除关键词
    - "区块链 挖矿 -骗局"       # 复杂规则组合
```

#### 语法说明
- **普通关键词**: 匹配任意一个关键词 (OR逻辑)
- **必须关键词**: `+关键词` 必须包含 (AND逻辑)
- **排除关键词**: `!关键词` 或 `-关键词` 不能包含
- **多关键词**: 用空格或逗号分隔多个关键词

### 📡 多渠道推送支持

#### 飞书 (Feishu)
- ✅ 卡片消息 (推荐)
- ✅ Markdown格式
- ✅ Webhook和应用API双支持

#### 钉钉 (DingTalk)
- ✅ Markdown格式
- ✅ Webhook推送
- ✅ 签名验证支持

#### Telegram
- ✅ Markdown格式
- ✅ 长消息自动分片
- ✅ 超链接预览

#### 邮件 (Email)
- ✅ HTML格式（推荐）
- ✅ 纯文本格式
- ✅ 多附件支持

## 系统架构

```
TrendAggregator
├── PushEngine           # 智能推送引擎
│   ├── 三种推送模式管理
│   ├── 智能去重算法
│   └── 推送历史追踪
├── KeywordFilter        # 关键词过滤器
│   ├── 复杂语法解析
│   ├── 匹配分数计算
│   └── 内容去重
├── ChannelManager       # 渠道管理器
│   ├── 多渠道适配
│   ├── 发送状态监控
│   └── 重试机制
└── PushFormatter        # 内容格式化器
    ├── 多格式支持
    ├── 平台特定优化
    └── 风格定制
```

## 核心算法

### 🧠 智能去重

```python
# 内容哈希去重
content_hash = md5(title + summary)[:16]
if content_hash in cache:
    return False  # 重复内容不推送

# 文本相似度去重
similarity = calculate_similarity(item1, item2)
if similarity > 0.8:
    return False  # 相似度过高不推送
```

### 📊 推送决策算法

```python
def should_push(push_type, items):
    # 1. 检查推送间隔
    if time_since_last_push < min_interval:
        return False
    
    # 2. 检查内容数量
    if len(filtered_items) < min_items:
        return False
    
    # 3. 增量模式检查
    if push_type == 'incremental':
        return has_new_content(items)
    
    return True
```

### 🎯 内容质量评分

基于TrendRadar算法：
- **排名权重 (60%)**: 各平台原始排名
- **持久性权重 (30%)**: 热点持续时间
- **质量权重 (10%)**: 内容质量和互动数据

## 配置指南

### 基础配置

```yaml
# config/push_settings.yaml
push:
  daily:
    enabled: true
    schedule: "0 8 * * *"        # 每天8点
    time_window: 24               # 24小时窗口
    min_items: 10                 # 最少10条
    max_items: 50                 # 最多50条
    channels: ["feishu"]          # 推送渠道
    
  current:
    enabled: true
    schedule: "0 * * * *"         # 每小时
    time_window: 1                # 1小时窗口
    min_items: 5                  # 最少5条
    max_items: 20                 # 最多20条
    channels: ["feishu", "telegram"]
    
  incremental:
    enabled: true
    schedule: "*/30 * * * *"      # 每30分钟
    time_window: 0.5              # 30分钟窗口
    min_items: 1                  # 最少1条
    max_items: 15                 # 最多15条
    channels: ["feishu"]
```

### 渠道配置

```yaml
channels:
  feishu:
    enabled: true
    webhook_url: "https://open.feishu.cn/..."
    app_id: "your_app_id"
    app_secret: "your_app_secret"
    chat_id: "your_chat_id"
    
  telegram:
    enabled: true
    bot_token: "your_bot_token"
    chat_id: "your_chat_id"
    
  email:
    enabled: false
    smtp_server: "smtp.gmail.com"
    username: "your_email"
    password: "your_password"
    to_addrs: ["recipient@example.com"]
```

### 关键词配置

```yaml
keywords:
  patterns:
    - "人工智能 机器学习 深度学习"  # AI相关
    - "+腾讯 -ads -广告"           # 腾讯相关，排除广告
    - "区块链 挖矿 骗局"           # 区块链相关，排除骗局
  filtering:
    enabled: true                  # 启用过滤
    strict_mode: false             # 非严格模式
    min_match_score: 1.0          # 最小匹配分数
```

## 使用指南

### 快速开始

1. **安装依赖**
```bash
cd trend-aggregator
pip install -r requirements.txt
```

2. **配置环境变量**
```bash
export FEISHU_WEBHOOK_URL="https://open.feishu.cn/..."
export TELEGRAM_BOT_TOKEN="your_bot_token"
```

3. **运行演示**
```bash
python src/main_push_demo.py
```

### 集成到现有系统

```python
from src.core.aggregator_new import TrendAggregator

# 初始化聚合器
config = load_config()
aggregator = TrendAggregator(config)

# 启动系统
await aggregator.start()

# 手动触发推送
success = await aggregator.manual_push('daily')

# 获取统计信息
stats = await aggregator.get_statistics()
```

### CLI命令

```bash
# 查看推送状态
./trend_aggregator_cli.py push status

# 手动推送
./trend_aggregator_cli.py push daily --force
./trend_aggregator_cli.py push current
./trend_aggregator_cli.py push incremental

# 查看统计
./trend_aggregator_cli.py push stats

# 测试关键词
./trend_aggregator_cli.py filter test "人工智能" "测试文本内容"
```

## 性能监控

### 推送统计指标

- **总推送次数**: 历史推送总数
- **成功率**: 推送成功的百分比
- **平均延迟**: 从触发到完成的平均时间
- **渠道健康度**: 各推送渠道的状态
- **内容质量**: 推送内容的评分分布

### 监控命令

```python
# 获取推送统计
stats = await push_engine.get_push_statistics()

# 检查渠道状态
channel_status = channel_manager.get_channel_status()

# 关键词过滤统计
keyword_stats = keyword_filter.get_keyword_statistics()

# 系统健康检查
health = await aggregator.health_check()
```

## 故障排查

### 常见问题

#### 1. 推送失败
**可能原因**:
- 渠道配置错误
- 网络连接问题
- 触发频率过高

**解决方法**:
```python
# 检查渠道配置
channel_status = channel_manager.validate_all_channels()

# 查看错误日志
logger.error(f"Push failed: {error_message}")

# 调整重试配置
channels.feishu.retry_count = 5
```

#### 2. 内容重复推送
**可能原因**:
- 去重算法失效
- 内容哈希冲突
- 时间窗口设置不当

**解决方法**:
```yaml
push:
  global:
    deduplication: true
    similarity_threshold: 0.8  # 调整相似度阈值
    time_window: 1.0          # 调整时间窗口
```

#### 3. 关键词过滤不生效
**可能原因**:
- 语法错误
- 大小写敏感
- 正则表达式问题

**解决方法**:
```python
# 测试关键词规则
result = keyword_filter.test_pattern(
    pattern="人工智能 -广告",
    test_text="人工智能新技术"
)

# 调整过滤配置
keyword_filter.update_keyword_patterns([
    "人工智能",
    "-广告",
    "+科技"
])
```

## 扩展开发

### 添加新渠道

1. **实现渠道基类**
```python
from ..channels.channel_manager import BaseChannel

class CustomChannel(BaseChannel):
    async def send_message(self, title, content, items):
        # 实现自定义推送逻辑
        pass
    
    def validate_config(self):
        # 验证配置
        return True
```

2. **注册渠道**
```python
channel_manager.register_channel('custom', CustomChannel(config))
```

### 添加新推送模式

1. **扩展推送引擎**
```python
# 在PushEngine中添加新模式
self.push_modes['custom'] = {
    'enabled': True,
    'schedule': 'custom_schedule',
    'time_window': 2.0,
    # ... 其他配置
}
```

2. **实现推送逻辑**
```python
async def process_custom_push(self, items):
    # 自定义推送逻辑
    pass
```

## 最佳实践

### 1. 推送频率优化
- **Daily模式**: 建议早晨或晚间推送
- **Current模式**: 避免工作时间高频推送
- **Incremental模式**: 设置合理的最小推送阈值

### 2. 内容质量控制
- 设置合适的最小推送条数
- 使用关键词过滤提升相关性
- 定期清理过期缓存数据

### 3. 渠道配置建议
- 为不同场景配置不同渠道
- 设置合理的重试机制
- 监控渠道健康状态

### 4. 安全考虑
- 使用环境变量存储敏感信息
- 定期轮换API密钥
- 限制推送频率避免滥用

## 版本历史

### v2.0.0 (重构版本)
- ✅ 完全重新设计推送引擎
- ✅ 实现TrendRadar三种推送模式
- ✅ 智能去重和相似度检测
- ✅ 复杂关键词语法支持
- ✅ 多渠道统一管理
- ✅ 完整的监控和统计

### v1.0.0 (初始版本)
- ✅ 基础热点聚合功能
- ✅ 简单推送机制
- ✅ 平台数据采集

## 贡献指南

欢迎提交Issue和Pull Request来改进推送系统！

### 开发环境设置

```bash
# 克隆代码
git clone <repository_url>
cd trend-aggregator

# 安装开发依赖
pip install -r requirements-dev.txt

# 运行测试
pytest tests/

# 代码格式化
black src/
flake8 src/
```

## 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 联系方式

如有问题或建议，请通过以下方式联系：

- 📧 Email: dev@example.com
- 💬 GitHub Issues: [项目Issues页面]
- 📖 文档: [完整文档链接]

---

*TrendRadar Push System - 让热点推送更智能！* 🚀