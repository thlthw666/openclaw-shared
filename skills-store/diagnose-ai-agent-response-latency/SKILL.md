---
name: "diagnose-ai-agent-response-latency"
description: "诊断和优化 AI 代理响应延迟问题的系统方法。当用户反馈「首字回复慢」「响应时间长」「HEARTBEAT 延迟」「模型反应慢」「等待时间过长」时使用。也适用于需要分析「上下文压缩影响」「记忆检索开销」「工具调用串行执行」「模型 TTFT 延迟」等性能瓶颈的场景。即使用户只是说「怎么这么慢」「卡住了」「要等很久」而没有明确提到技术细节,也应该触发此技能进行系统性诊断。涵盖从时间戳分析、上下文 token 计算、流程检查项识别到优化方案制定的完整流程。"
metadata: { "openclaw": { "emoji": "⏱️" } }
---

# AI 代理响应延迟诊断与优化

帮助你系统性地诊断 AI 代理响应慢的根本原因,并提供分层优化方案,从立即可执行的流程调整到需要配置的架构改进。

## 何时使用此技能

- 用户反馈首字回复时间过长(如 HEARTBEAT 响应超过 10 秒)
- 需要分析上下文压缩、记忆检索、工具调用等环节的性能开销
- 模型响应延迟明显,需要定位是输入处理还是生成速度问题
- 需要在不改变核心功能的前提下优化交互体验

## 诊断步骤

### 1. 确认实际延迟时间

从用户消息的时间戳到助手首字回复的时间戳,计算精确耗时。

**为什么重要**: 主观感受可能不准确,精确时间戳能帮助判断是否真的存在性能问题(如 27 秒明显异常,而 3 秒可能是正常范围)。

```bash
# 从对话记录中提取时间戳
用户消息时间: 03:35:36
助手回复时间: 03:36:03
实际延迟: 27 秒
```

### 2. 分析输入上下文规模

检查当前会话的 token 使用情况,特别关注:
- 上下文压缩摘要的批次数和总 token 数
- 记忆检索结果的数量和内容长度
- Bootstrap 文件注入的大小(如 AGENTS.md 是否被截断)

**为什么重要**: 大输入会显著增加模型的首字延迟(TTFT),特别是当上下文包含多批次结构化摘要时。

```
示例分析:
- 3 批次结构化摘要: ~5000 tokens
- 2 条记忆检索结果: ~3000 tokens
- Bootstrap 文件: ~2000 tokens
- 总输入: ~59k tokens (接近上下文窗口的 30%)
```

### 3. 识别流程检查项开销

列出当前请求执行的所有工具调用和检查项:
- 记忆系统查询(`search_memory`)
- 会话状态检查(`session_status`)
- 日志写入操作(`trajectory_logger`)
- 其他串行执行的工具

**为什么重要**: 即使单个操作很轻量,串行执行多个检查项会累积延迟。HEARTBEAT 这类简单响应不应该触发复杂的记忆检索。

### 4. 评估模型本身的延迟特性

确认当前使用的模型及其 TTFT 特性:
- 模型名称和版本(如 `ccvibe/claude-sonnet-4-6`)
- 该模型在大输入时的已知延迟表现
- 是否启用了 streaming 模式

**为什么重要**: 不同模型的首字延迟差异可达数倍,选择合适的模型是优化的关键。

## 优化方案

### 立即可执行的优化

这些优化不需要修改配置,可以通过调整代理行为立即生效:

#### 跳过不必要的记忆检索

```python
# HEARTBEAT 等简单响应时,检查是否真的需要历史上下文
if request_type == "HEARTBEAT" and context_usage < 0.7:
    # 直接回复,不调用 search_memory
    return "HEARTBEAT_OK"
```

**原因**: 记忆检索会增加 2-5 秒延迟,且 HEARTBEAT 通常不需要历史信息。

#### 减少工具调用

```python
# 只在必要时执行 session_status
if context_usage > 0.8 or has_error_signal:
    check_session_status()
```

**原因**: 每次工具调用都是一次额外的 I/O 操作,串行执行会累积延迟。

#### 优化上下文压缩策略

- 减少注入的摘要批次数(如只保留最近 2 批而非 3 批)
- 提高摘要的压缩率(用更简洁的语言)
- 对于 HEARTBEAT 等轻量请求,完全跳过摘要注入

**原因**: 减少输入 token 能直接降低模型的处理时间。

### 需要配置的优化

这些优化需要修改系统配置或架构:

#### 切换到更快的模型

```yaml
# 为 HEARTBEAT 等轻量请求使用快速模型
heartbeat_model: "grok-4.20"  # TTFT < 1s
default_model: "ccvibe/claude-sonnet-4-6"  # 用于复杂推理
```

**原因**: 专门的快速模型能将 HEARTBEAT 响应时间从 27 秒降到 2-3 秒。

#### 启用 streaming 模式

```python
# 让用户能看到"正在处理"的状态
response = model.generate(
    prompt=prompt,
    stream=True,
    on_token=lambda token: display_progress(token)
)
```

**原因**: 即使总时间不变,streaming 能改善主观体验,用户不会觉得"卡住了"。

#### 异步执行非关键检查

```python
# 将日志写入等操作改为异步
asyncio.create_task(trajectory_logger.write(event))
# 立即返回响应,不等待日志写入完成
return "HEARTBEAT_OK"
```

**原因**: 非关键操作不应该阻塞用户响应。

## 常见陷阱与解决方案

### ❌ 陷阱 1: 盲目减少上下文导致功能退化

**错误做法**: 为了降低延迟,直接删除所有上下文压缩摘要。

**为什么失败**: 复杂对话需要历史上下文才能保持连贯性,完全删除会导致代理"失忆"。

**✅ 正确做法**: 根据请求类型动态调整上下文注入策略:
```python
if request_type in ["HEARTBEAT", "simple_query"]:
    inject_context = False
elif request_type in ["complex_reasoning", "multi_turn_task"]:
    inject_context = True
    max_summary_batches = 3
```

### ❌ 陷阱 2: 只关注模型延迟,忽略工具调用开销

**错误做法**: 认为"模型慢"是唯一原因,只尝试切换模型。

**为什么失败**: 实际测量发现,串行执行的工具调用(记忆检索 + 会话检查 + 日志写入)可能占总延迟的 40%。

**✅ 正确做法**: 用时间戳分段测量每个环节:
```python
t0 = time.time()
memory_results = search_memory(query)
t1 = time.time()
session_status = check_session()
t2 = time.time()
response = model.generate(prompt)
t3 = time.time()

print(f"记忆检索: {t1-t0:.2f}s, 会话检查: {t2-t1:.2f}s, 模型生成: {t3-t2:.2f}s")
```

### ❌ 陷阱 3: 过度优化导致代码复杂化

**错误做法**: 为每种请求类型写专门的优化分支,代码变得难以维护。

**为什么失败**: 优化收益递减,而维护成本线性增长。

**✅ 正确做法**: 先实施 80/20 原则的优化(如只优化 HEARTBEAT 和高频简单查询),保持代码简洁:
```python
# 简单的二分策略
if is_lightweight_request(request):
    return fast_path_handler(request)
else:
    return full_context_handler(request)
```

## 关键配置示例

### 分层模型配置

```yaml
# config/models.yaml
models:
  fast:
    name: "grok-4.20"
    max_tokens: 1000
    use_cases: ["heartbeat", "simple_query", "status_check"]
  
  standard:
    name: "ccvibe/claude-sonnet-4-6"
    max_tokens: 4000
    use_cases: ["reasoning", "code_generation", "analysis"]
```

### 上下文注入策略

```python
# context_manager.py
class ContextInjectionStrategy:
    def get_context_for_request(self, request_type, context_usage):
        if request_type == "HEARTBEAT":
            return {
                "summary_batches": 0,
                "memory_search": False,
                "bootstrap_files": []
            }
        elif context_usage < 0.5:
            return {
                "summary_batches": 2,
                "memory_search": True,
                "bootstrap_files": ["AGENTS.md"]
            }
        else:
            return {
                "summary_batches": 3,
                "memory_search": True,
                "bootstrap_files": ["AGENTS.md", "PROJECT_CONTEXT.md"]
            }
```

### 异步工具调用包装器

```python
# tools/async_wrapper.py
import asyncio
from functools import wraps

def async_non_blocking(func):
    """将非关键工具调用改为异步执行"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        asyncio.create_task(func(*args, **kwargs))
        return None  # 立即返回,不等待完成
    return wrapper

@async_non_blocking
def trajectory_logger_write(event):
    """异步写入日志,不阻塞响应"""
    with open("trajectory.jsonl", "a") as f:
        f.write(json.dumps(event) + "\n")
```

## 环境与前置条件

- **Python 版本**: 3.8+ (需要 asyncio 支持)
- **必需工具**: 
  - `time` 模块(用于时间戳测量)
  - `asyncio`(用于异步优化)
- **可选工具**:
  - 性能分析工具(如 `cProfile`, `py-spy`)
  - 日志聚合系统(用于分析历史延迟模式)
- **权限要求**: 
  - 读取会话历史和日志文件
  - 修改模型配置(如果需要切换模型)

## 诊断检查清单

在开始优化前,完成以下检查:

- [ ] 确认实际延迟时间(用时间戳,不是主观感受)
- [ ] 测量当前上下文 token 使用率
- [ ] 列出所有串行执行的工具调用
- [ ] 确认当前模型及其 TTFT 特性
- [ ] 检查是否有 Bootstrap 文件被截断(可能影响功能)
- [ ] 验证记忆检索是否真的必要(对于当前请求类型)
- [ ] 确认是否启用了 streaming 模式

## 验证优化效果

优化后,用相同的请求类型测试:

```python
# 优化前
用户: HEARTBEAT
助手: (27 秒后) HEARTBEAT_OK

# 优化后(跳过记忆检索 + 减少工具调用)
用户: HEARTBEAT
助手: (3 秒后) HEARTBEAT_OK

# 改进: 延迟降低 89%
```

记录优化前后的关键指标:
- 首字延迟(TTFT)
- 总响应时间
- 上下文 token 使用量
- 工具调用次数

如果优化后延迟仍然过高,重新执行诊断步骤,可能存在其他瓶颈(如网络延迟、数据库查询慢等)。