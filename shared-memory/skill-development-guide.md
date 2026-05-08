# Skill 开发规范

> 创建时间：2026-05-08  
> 适用范围：六代理共享（general / trend / stock / writer / cognitive / tech）

---

## 一、Skill 开发流程（强制）

### 1.1 五步开发法

```
1. 手动验证 → 2. 编写 SKILL.md → 3. 触发词测试 → 4. 错误处理测试 → 5. 文档润色
```

#### 第一步：手动验证（必须）

**目的**：确认技术方案可行，避免纸上谈兵。

**操作**：
1. 先和 AI 手动执行一遍完整流程
2. 记录每一步的命令、API 调用、返回结果
3. 确认所有依赖都可用（命令行工具、API Key、网络访问）
4. 记录踩坑点和解决方案

**示例**：
```bash
# 手动验证 IP 查询功能
curl "http://ip-api.com/json/8.8.8.8?lang=zh-CN"
# 确认返回 JSON 格式正确，包含 country、city、isp 等字段
```

**通过标准**：至少成功执行 3 次，结果稳定。

---

#### 第二步：编写 SKILL.md（按模板）

**文件结构**：
```
skills/
  my-skill/
    SKILL.md          ← 必须
    scripts/          ← 可选，需要跑脚本时用
      script.py
    references/       ← 可选，参考文档
      api-docs.md
```

**SKILL.md 模板**：
```markdown
---
name: skill-name
description: >
  技能描述。触发条件：列出所有可能的触发词，越具体越好。
  中英文触发词都要写。
---

# 技能名称

## 步骤

1. 从用户消息中提取关键信息
2. 调用工具/API（具体到命令级别）
3. 解析返回结果
4. 按以下格式回复用户

## 输出格式

（给出明确的输出模板）

## 错误处理

- 场景 1 → 处理方式
- 场景 2 → 处理方式
- 场景 3 → 处理方式

## 依赖

- 命令行工具：xxx（安装方式）
- API Key：xxx（获取方式）
- 网络访问：xxx（需要访问的域名）
```

**关键原则**：
- ✅ **步骤要具体**：`调用 API 获取数据` ❌ → `调用 web_fetch 访问 https://...，解析 JSON 的 results 字段` ✅
- ✅ **错误处理必须写**：不写 AI 遇到异常会瞎猜
- ✅ **依赖要明确**：列出所有外部依赖和安装方式

---

#### 第三步：触发词测试（至少 5 种表达）

**目的**：确保 AI 能识别各种用户表达方式。

**测试用例**：
```
# IP 查询 Skill 触发词测试
1. "帮我查一下 8.8.8.8 是哪里的"          ← 直接问法
2. "这个 IP 地址是哪个国家的"             ← 间接问法
3. "查询 IP 归属地"                      ← 专业术语
4. "8.8.8.8 在哪"                       ← 简化问法
5. "Check IP location for 8.8.8.8"     ← 英文问法
```

**通过标准**：5 种表达方式都能正确触发。

**不通过时**：在 `description` 中补充更多触发词。

---

#### 第四步：错误处理测试（至少 3 种异常）

**目的**：确保 Skill 在异常情况下不会崩溃。

**测试场景**：
1. **API 返回错误**：模拟 API 返回 `status: fail`
2. **网络超时**：断网或设置短超时时间
3. **无效输入**：传入格式错误的参数

**示例**：
```bash
# 测试 IP 查询 Skill 错误处理
1. 查询内网 IP（192.168.1.1）→ 应提示"可能是内网 IP"
2. 查询无效 IP（999.999.999.999）→ 应提示"无效 IP 地址"
3. 网络断开 → 应提示"网络超时，请稍后重试"
```

**通过标准**：所有异常都有明确的错误提示，不会返回原始错误信息。

---

#### 第五步：文档润色（可选，推荐）

**工具**：`skill-evolution-manager`

**操作**：
```bash
python3 ~/.openclaw/skills/skill-evolution-manager/scripts/evolve.py \
  --skill-path ~/.openclaw/workspace-general-agent/skills/my-skill \
  --action polish
```

**效果**：
- 自动补全缺失的章节
- 优化描述语言
- 生成参考文档索引

---

## 二、SKILL.md 质量检查清单

### 2.1 必查项（不通过不允许发布）

- [ ] **description 包含至少 5 个触发词**（中英文）
- [ ] **步骤具体到命令级别**（不能有"调用 API 获取数据"这种模糊描述）
- [ ] **错误处理覆盖至少 3 种常见异常**
- [ ] **输出格式有明确模板**
- [ ] **相对路径正确**（相对于 workspace 根目录）

### 2.2 建议项（提升质量）

- [ ] 提供完整的依赖安装说明
- [ ] 提供示例输入输出
- [ ] 提供参考文档链接
- [ ] 提供测试用例
- [ ] 提供性能优化建议

---

## 三、触发词编写技巧

### 3.1 错误示例 vs 正确示例

❌ **错误**：
```yaml
description: "天气相关"
```

✅ **正确**：
```yaml
description: >
  获取天气信息。触发条件：用户问天气、气温、是否下雨、
  穿什么衣服、需不需要带伞、今天出行、weather、temperature、
  rain forecast 等问题时触发。
```

### 3.2 触发词覆盖原则

1. **直接问法**："帮我查天气"
2. **间接问法**："今天穿什么衣服合适"
3. **专业术语**："查询气象数据"
4. **简化问法**："天气怎么样"
5. **英文问法**："What's the weather like"
6. **相关场景**："需要带伞吗"

### 3.3 中英文双语支持

**必须同时包含中英文触发词**，因为：
- 用户可能用英文提问
- 其他代理可能用英文调用
- 提升国际化兼容性

---

## 四、错误处理最佳实践

### 4.1 三层错误处理

```
1. 输入验证 → 2. 执行保护 → 3. 输出友好化
```

#### 第一层：输入验证

**目的**：在执行前拦截无效输入。

**示例**：
```python
# IP 查询 Skill 输入验证
import re

def validate_ip(ip: str) -> bool:
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    # 检查每个数字是否在 0-255 范围内
    parts = ip.split('.')
    return all(0 <= int(part) <= 255 for part in parts)
```

#### 第二层：执行保护

**目的**：捕获执行过程中的异常。

**示例**：
```python
try:
    response = requests.get(url, timeout=5)
    response.raise_for_status()
except requests.Timeout:
    return "网络超时，请稍后重试"
except requests.HTTPError as e:
    return f"API 返回错误：{e.response.status_code}"
except Exception as e:
    return f"未知错误：{str(e)}"
```

#### 第三层：输出友好化

**目的**：将技术错误转换为用户可理解的提示。

**对照表**：

| 技术错误 | 友好提示 |
|---------|---------|
| `ConnectionError` | "网络连接失败，请检查网络" |
| `Timeout` | "请求超时，请稍后重试" |
| `401 Unauthorized` | "API Key 无效或已过期" |
| `429 Too Many Requests` | "请求过于频繁，请稍后再试" |
| `500 Internal Server Error` | "服务暂时不可用，请稍后重试" |

---

## 五、依赖管理规范

### 5.1 依赖声明格式

在 SKILL.md 中明确声明所有依赖：

```markdown
## 依赖

### 命令行工具
- `yt-dlp`：视频下载工具
  - 安装：`pip install yt-dlp`
  - 验证：`yt-dlp --version`

### Python 库
- `requests`：HTTP 请求库
  - 安装：`pip install requests`
  - 版本要求：>= 2.28.0

### API Key
- Tavily API Key
  - 获取方式：https://tavily.com/api
  - 配置位置：`~/.openclaw/openclaw.json` 中的 `tavily.apiKey`

### 网络访问
- 需要访问：`https://api.tavily.com`
- 需要访问：`https://api.siliconflow.cn`
```

### 5.2 依赖检查脚本（推荐）

在 `scripts/` 目录下提供依赖检查脚本：

```bash
#!/bin/bash
# scripts/check_dependencies.sh

echo "检查依赖..."

# 检查命令行工具
if ! command -v yt-dlp &> /dev/null; then
    echo "❌ yt-dlp 未安装"
    exit 1
fi

# 检查 Python 库
python3 -c "import requests" 2>/dev/null || {
    echo "❌ requests 未安装"
    exit 1
}

# 检查 API Key
if ! grep -q "tavily.apiKey" ~/.openclaw/openclaw.json; then
    echo "⚠️  Tavily API Key 未配置"
fi

echo "✅ 所有依赖检查通过"
```

---

## 六、性能优化建议

### 6.1 缓存策略

**适用场景**：API 调用结果短时间内不会变化。

**示例**：
```python
import time
from functools import lru_cache

@lru_cache(maxsize=128)
def get_weather(city: str, timestamp: int) -> dict:
    """缓存 5 分钟内的天气查询结果"""
    # timestamp 精确到 5 分钟
    return fetch_weather_api(city)

# 调用时传入当前时间戳（精确到 5 分钟）
current_5min = int(time.time() / 300) * 300
weather = get_weather("北京", current_5min)
```

### 6.2 超时控制

**原则**：所有外部调用都要设置超时。

**推荐值**：
- API 调用：5-10 秒
- 文件下载：30-60 秒
- 复杂计算：根据实际情况

**示例**：
```python
response = requests.get(url, timeout=5)  # 5 秒超时
```

### 6.3 并发控制

**适用场景**：需要批量调用 API。

**示例**：
```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def batch_query(items: list) -> list:
    results = []
    with ThreadPoolExecutor(max_workers=3) as executor:  # 最多 3 个并发
        futures = {executor.submit(query_api, item): item for item in items}
        for future in as_completed(futures):
            results.append(future.result())
    return results
```

---

## 七、测试用例模板

### 7.1 基础测试用例

```markdown
## 测试用例

### TC-001：正常流程
- **输入**：查询 8.8.8.8 的 IP 归属地
- **预期输出**：
  ```
  🌐 IP 查询结果：8.8.8.8
  📍 位置：美国 加利福尼亚州 山景城
  🏢 ISP：Google LLC
  ⏰ 时区：America/Los_Angeles
  ```

### TC-002：无效输入
- **输入**：查询 999.999.999.999
- **预期输出**：可能是内网 IP 或无效地址

### TC-003：网络超时
- **输入**：断网后查询 8.8.8.8
- **预期输出**：请求超时，请稍后重试
```

### 7.2 边界测试用例

```markdown
### TC-004：内网 IP
- **输入**：查询 192.168.1.1
- **预期输出**：可能是内网 IP 或无效地址

### TC-005：IPv6 地址
- **输入**：查询 2001:4860:4860::8888
- **预期输出**：当前仅支持 IPv4 地址

### TC-006：空输入
- **输入**：查询 IP 归属地（不提供 IP）
- **预期输出**：请提供要查询的 IP 地址
```

---

## 八、常见问题排查

### 8.1 Skill 不触发

**排查步骤**：
1. 检查 `description` 是否包含用户的表达方式
2. 检查 Skill 文件路径是否正确
3. 检查 SKILL.md 的 YAML frontmatter 格式是否正确
4. 运行 `openclaw skills check` 验证 Skill 可用性

**解决方案**：
- 在 `description` 中补充更多触发词
- 确保 SKILL.md 在正确的目录下
- 修复 YAML 格式错误

### 8.2 Skill 触发但执行失败

**排查步骤**：
1. 检查依赖是否安装
2. 检查 API Key 是否配置
3. 检查网络是否可达
4. 查看错误日志

**解决方案**：
- 运行 `scripts/check_dependencies.sh` 检查依赖
- 在 `openclaw.json` 中配置 API Key
- 测试网络连接
- 根据错误日志修复问题

### 8.3 Skill 执行慢

**排查步骤**：
1. 检查是否有不必要的 API 调用
2. 检查是否有阻塞操作
3. 检查是否有大文件读写

**解决方案**：
- 增加缓存机制
- 使用异步调用
- 优化文件读写逻辑

---

## 九、Skill 发布清单

### 9.1 发布前检查

- [ ] 通过所有质量检查清单
- [ ] 通过所有测试用例
- [ ] 文档完整且清晰
- [ ] 依赖声明完整
- [ ] 错误处理完善

### 9.2 发布方式

#### 本地安装
```bash
# 复制到 workspace skills 目录
cp -r my-skill ~/.openclaw/workspace-general-agent/skills/

# 验证安装
openclaw skills check
```

#### 共享到 ClawHub（可选）
```bash
# 发布到 ClawHub
clawhub publish my-skill

# 其他用户安装
clawhub install my-skill
```

### 9.3 发布后维护

- 定期检查 Skill 是否正常工作
- 根据用户反馈优化触发词
- 根据 API 变化更新代码
- 记录已知问题和解决方案

---

## 十、参考资料

### 10.1 官方文档
- OpenClaw Skill 开发指南：`/usr/lib/node_modules/openclaw/docs/skills.md`
- ClawHub 技能市场：https://clawhub.ai

### 10.2 示例 Skill
- `wechat-reader`：微信文章阅读器
- `tavily-search`：Tavily AI 搜索引擎
- `weather`：天气查询

### 10.3 工具
- `skill-evolution-manager`：技能进化管理器
- `skill-graph-auditor`：技能图谱审计工具
- `openclaw skills check`：技能健康检查

---

## 十一、版本历史

| 版本 | 日期 | 变更内容 |
|------|------|---------|
| v1.0 | 2026-05-08 | 初始版本，定义五步开发法和质量检查清单 |

---

## 十二、附录：完整示例

### 示例：IP 查询 Skill

**目录结构**：
```
skills/ip-lookup/
  SKILL.md
  scripts/
    check_dependencies.sh
  tests/
    test_cases.md
```

**SKILL.md**：
```markdown
---
name: ip-lookup
description: >
  IP 地址查询。触发条件：用户要求查询 IP 地址、IP 归属地、
  IP 定位、"这个 IP 是哪里的"、"帮我查一下 XX.XX.XX.XX"、
  "Check IP location"、"IP lookup"、"Where is this IP" 等。
---

# IP 地址查询

## 步骤

1. 从用户消息中提取 IP 地址
2. 验证 IP 地址格式（IPv4，0-255 范围）
3. 调用 web_fetch 访问：`http://ip-api.com/json/{IP地址}?lang=zh-CN`
4. 解析返回的 JSON 数据
5. 按以下格式回复用户

## 输出格式

🌐 IP 查询结果：{IP}
📍 位置：{country} {regionName} {city}
🏢 ISP：{isp}
⏰ 时区：{timezone}

## 错误处理

- API 返回 `"status": "fail"` → 告诉用户"可能是内网 IP 或无效地址"
- 网络超时 → 告诉用户"请求超时，请稍后重试"
- 无效 IP 格式 → 告诉用户"请提供有效的 IPv4 地址"

## 依赖

### 网络访问
- 需要访问：`http://ip-api.com`
- 无需 API Key（免费服务）

### 限制
- 免费版限制：45 次/分钟
- 仅支持 IPv4 地址
```

---

**结束**
