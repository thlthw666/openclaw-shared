---
name: "browser-use-visual-automation"
description: "使用 Browser Use 0.12 执行基于视觉识别的浏览器自动化任务。适用于需要绕过反爬虫、处理动态页面、自动填表、价格监控、UI 测试等场景。当用户提到'浏览器自动化'、'爬取动态页面'、'绕过验证码'、'模拟真人操作'、'视觉识别点击'、'不依赖 DOM selector'、'反爬虫'、'电商监控'、'自动化测试'时触发。Browser Use 使用截图 + 坐标定位代替传统 DOM selector，Token 用量减半，具备自我修复能力。"
metadata: { "openclaw": { "emoji": "🤖" } }
---

# Browser Use 视觉优先浏览器自动化

使用 Browser Use 0.12 执行基于视觉识别的浏览器自动化任务，无需手写 selector，支持反爬虫绕过和自我修复。

## 何时使用此技能

- 需要爬取动态页面（JavaScript 渲染的内容）
- 遇到反爬虫检测（传统 Playwright/Selenium 被封）
- 需要模拟真人操作（鼠标轨迹、随机延迟）
- UI 频繁变化，不想维护脆弱的 DOM selector
- 需要自动填表、点击、提取数据，但页面结构复杂
- 电商价格监控、自动化测试、智能客服等场景

## 执行步骤

### 1. 安装 Browser Use
```bash
pip install browser-use --break-system-packages
```

**为什么需要 `--break-system-packages`**：
- Browser Use 依赖 `rich`、`pydantic` 等包，可能与系统已安装版本冲突
- 使用此参数强制安装到系统 Python 环境
- 如果环境允许，推荐使用虚拟环境：`python -m venv venv && source venv/bin/activate`

### 2. 解决依赖冲突
Browser Use 对依赖版本要求严格，常见冲突：

**pydantic 版本冲突**：
```bash
pip install pydantic==2.10.5 pydantic-core==2.27.2 --break-system-packages
```

**openai 版本死锁**：
- Browser Use 要求 `openai==2.16.0`
- `langchain-openai` 要求 `openai>=2.26.0`
- **解决方案**：不使用 `langchain-openai`，直接用 `openai` 库

### 3. 编写自动化脚本
```python
import os
from browser_use import Agent
from openai import OpenAI

# 初始化 OpenAI 客户端
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# 创建 Agent
agent = Agent(
    task="访问这个微信文章 https://mp.weixin.qq.com/s/xp0z764xqiPKdAxVESxngw，提取标题和主要内容",
    llm=client
)

# 执行任务
result = agent.run()
print(result)
```

**为什么这样写**：
- `task` 参数用自然语言描述任务，无需手写代码
- `llm` 参数传入 OpenAI 客户端，Browser Use 会自动调用 GPT-4o 进行视觉识别
- `agent.run()` 返回执行结果（提取的内容）

### 4. 运行脚本
```bash
python test_browser_use.py
```

**执行过程**：
1. Browser Use 启动 Chrome 浏览器（通过 CDP 协议）
2. 访问目标 URL
3. 截图识别页面元素（标题、正文）
4. 提取内容并返回

### 5. 处理验证码和反爬虫
Browser Use 的优势在于"真人操作模拟"：
- **鼠标轨迹**：移动鼠标时模拟真人的贝塞尔曲线轨迹
- **随机延迟**：点击、输入时加入随机延迟（100-500ms）
- **视觉识别**：不依赖 DOM，反爬虫检测不到 `navigator.webdriver`

**示例：处理滑块验证码**
```python
agent = Agent(
    task="访问淘宝，搜索'机械键盘'，如果遇到滑块验证码，拖动滑块完成验证",
    llm=client
)
result = agent.run()
```

Browser Use 会：
1. 截图识别滑块位置
2. 模拟真人拖动（非线性轨迹）
3. 验证成功后继续执行任务

## 陷阱与解决方案

### ❌ 陷阱 1：使用 `langchain-openai` 导致依赖死锁
**错误现象**：
```
ERROR: Cannot install browser-use and langchain-openai because these package versions have conflicting dependencies.
```

**原因**：
- Browser Use 要求 `openai==2.16.0`
- `langchain-openai` 要求 `openai>=2.26.0`
- pip 无法同时满足两个版本要求

**✅ 解决方案**：
不使用 `langchain-openai`，直接用 `openai` 库：
```python
from openai import OpenAI
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
agent = Agent(task="...", llm=client)
```

---

### ❌ 陷阱 2：使用 Browser Use 专用模型 `bu-latest` 失败
**错误现象**：
```
Error: Model 'bu-latest' not found
```

**原因**：
- `bu-latest` 是 Browser Use 官方 API 的专用模型
- 需要单独申请 Browser Use API Key
- 使用标准 OpenAI API Key 无法调用

**✅ 解决方案**：
使用标准 OpenAI 模型（如 `gpt-4o`）：
```python
from openai import OpenAI
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
# Browser Use 会自动使用 gpt-4o 进行视觉识别
```

---

### ❌ 陷阱 3：Token 用量过高
**错误现象**：
- 每次执行任务消耗 10,000+ tokens
- 成本过高

**原因**：
- 传统方案传输完整 DOM 树（10,000+ tokens）
- Browser Use 默认传输完整截图（~1,000 tokens）

**✅ 解决方案**：
结合 Prompt Caching 优化：
```python
# 缓存通用指令
system_prompt = """
你是一个浏览器自动化 Agent。
执行步骤：
1. 截图识别目标元素
2. 点击坐标 (x, y)
3. 验证操作是否成功
4. 失败则重试
"""

agent = Agent(
    task="...",
    llm=client,
    system_prompt=system_prompt  # 这部分会被 Prompt Caching 缓存
)
```

**效果**：
- 首次执行：1,000 tokens（截图）
- 后续执行：100 tokens（只传任务描述，截图被缓存）
- Token 用量再减 90%

---

### ❌ 陷阱 4：浏览器启动失败
**错误现象**：
```
Error: Chrome not found
```

**原因**：
- Browser Use 需要 Chrome 浏览器
- 系统未安装 Chrome 或路径不正确

**✅ 解决方案**：
安装 Chrome 并配置路径：
```bash
# Ubuntu/Debian
sudo apt install google-chrome-stable

# macOS
brew install --cask google-chrome
```

如果 Chrome 已安装但路径不正确：
```python
from browser_use import Agent, Browser

browser = Browser(chrome_path="/usr/bin/google-chrome")
agent = Agent(task="...", llm=client, browser=browser)
```

## 核心代码与配置

### 最小可用示例
```python
import os
from browser_use import Agent
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

agent = Agent(
    task="去京东搜索 iPhone 15，找到最便宜的那个，截图给我",
    llm=client
)

result = agent.run()
print(result)
```

### 完整示例：电商价格监控
```python
import os
from browser_use import Agent
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

agent = Agent(
    task="""
    去淘宝搜索'机械键盘'，找到销量最高的前 3 个商品。
    提取以下信息：
    1. 商品标题
    2. 价格
    3. 销量
    4. 店铺名称
    
    返回 JSON 格式：
    [
        {"title": "...", "price": "...", "sales": "...", "shop": "..."},
        ...
    ]
    """,
    llm=client
)

result = agent.run()
print(result)
```

### 自我修复机制示例
```python
agent = Agent(
    task="""
    访问 https://example.com，点击"登录"按钮。
    如果点击失败（未出现登录弹窗），重新识别按钮位置并重试。
    最多重试 3 次。
    """,
    llm=client
)

result = agent.run()
```

Browser Use 会自动执行：
1. 截图识别"登录"按钮
2. 点击坐标 (x, y)
3. 截图验证：是否出现登录弹窗？
4. 如果没出现 → 重新识别 → 再点一次
5. 如果出现 → 返回成功

## 环境与前置条件

### 必需依赖
- Python 3.8+
- `browser-use==0.12.0`
- `openai>=2.16.0`（不使用 `langchain-openai`）
- `pydantic==2.10.5`
- `pydantic-core==2.27.2`
- Chrome 浏览器

### 环境变量
```bash
export OPENAI_API_KEY="sk-..."
```

### 系统要求
- **Linux**：需要安装 Chrome 和 X11（或使用 headless 模式）
- **macOS**：需要安装 Chrome
- **Windows**：需要安装 Chrome

### 权限要求
- 读写文件权限（保存截图）
- 网络访问权限（访问目标网站）
- 浏览器启动权限

## 配套文件

- `scripts/test_browser_use.py` — 测试脚本，验证 Browser Use 是否正常工作
- `scripts/improve_skills.py` — 批量改进技能脚本，扫描所有技能并生成改进建议

## Companion files

- `references/browser-use-dependency-resolution.md` — reference documentation