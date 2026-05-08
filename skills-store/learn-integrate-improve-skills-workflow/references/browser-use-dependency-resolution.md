# Browser Use 依赖冲突解决方案

## 问题背景

Browser Use 0.12 对依赖版本要求严格，与常用库存在版本冲突：

### 核心冲突

1. **openai 版本死锁**
   - `browser-use` 要求 `openai==2.16.0`
   - `langchain-openai` 要求 `openai>=2.26.0`
   - pip 无法同时满足两个版本要求

2. **pydantic 版本冲突**
   - `browser-use` 要求 `pydantic>=2.0,<3.0`
   - 系统已安装的其他包可能要求不同版本
   - `pydantic-core` 版本必须与 `pydantic` 匹配

3. **rich 包冲突**
   - 系统已安装 `rich`，版本可能不兼容
   - 使用 `--break-system-packages` 强制覆盖

## 解决方案

### 方案 1：不使用 langchain-openai（推荐）

**原理**：直接使用 `openai` 库，避免版本冲突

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

**优点**：
- 无依赖冲突
- 代码简洁
- Browser Use 会自动使用 `gpt-4o` 进行视觉识别

**缺点**：
- 无法使用 LangChain 的其他功能（如 memory、chains）

### 方案 2：使用虚拟环境隔离

```bash
# 创建虚拟环境
python -m venv browser_use_env

# 激活虚拟环境
source browser_use_env/bin/activate  # Linux/macOS
# 或
browser_use_env\Scripts\activate  # Windows

# 安装 browser-use
pip install browser-use

# 安装 openai（会自动安装 2.16.0）
pip install openai==2.16.0
```

**优点**：
- 完全隔离，不影响系统环境
- 可以安装任意版本的依赖

**缺点**：
- 需要每次激活虚拟环境
- 占用额外磁盘空间

### 方案 3：强制安装（不推荐）

```bash
# 强制安装到系统环境
pip install browser-use --break-system-packages

# 如果遇到 pydantic 冲突，手动降级
pip install pydantic==2.10.5 pydantic-core==2.27.2 --break-system-packages

# 如果遇到 openai 冲突，卸载 langchain-openai
pip uninstall langchain-openai -y
pip install openai==2.16.0 --break-system-packages
```

**优点**：
- 快速解决问题

**缺点**：
- 可能破坏系统环境
- 可能导致其他工具无法使用

## 常见错误与解决

### 错误 1：Model 'bu-latest' not found

**原因**：`bu-latest` 是 Browser Use 官方 API 的专用模型，需要单独申请 API Key

**解决**：使用标准 OpenAI 模型
```python
from openai import OpenAI
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
agent = Agent(task="...", llm=client)
```

### 错误 2：pydantic version mismatch

**原因**：`pydantic` 和 `pydantic-core` 版本不匹配

**解决**：同时安装匹配的版本
```bash
pip install pydantic==2.10.5 pydantic-core==2.27.2 --break-system-packages
```

### 错误 3：Cannot install browser-use and langchain-openai

**原因**：openai 版本冲突

**解决**：不使用 langchain-openai，直接用 openai 库（见方案 1）

## 推荐配置

**生产环境**：
- 使用虚拟环境（方案 2）
- 不依赖 langchain-openai
- 固定依赖版本（requirements.txt）

**开发环境**：
- 使用方案 1（直接用 openai 库）
- 简单快速，无需额外配置

**测试环境**：
- 使用 Docker 容器隔离
- 避免污染宿主机环境
