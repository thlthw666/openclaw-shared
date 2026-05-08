# 上下文压力应对

## 信号触发条件
通过 session_status 检测 context 使用率。

## 分级响应
- <50%: 正常运作。
- 50-70%: 增加警觉，每轮写关键点到 daily notes。
- 70-85%: 主动 flush，立即写重要内容到 memory。
- >85%: 紧急 flush，停止一切先写完整上下文摘要。

## Working Buffer
context >60% 后，创建/清空 `memory/working-buffer.md`，每轮对话追加摘要。压缩后先读 buffer 恢复上下文，不问"我们在聊什么"。

## 要 flush 的内容
决策及理由、行动项、开放问题、继续对话所需的一切。
