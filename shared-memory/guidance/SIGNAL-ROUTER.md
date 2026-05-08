# Signal-Driven Guidance Router

## 核心理念

不要一股脑加载所有规则。检测任务信号，按需组装行为引导。

## 信号分类

| 信号 | 触发条件 | 加载模块 |
|------|----------|----------|
| `LONG_TASK` | 预计 >5 分钟或 >5 次工具调用 | `long-task.md` |
| `FEISHU_DELIVERY` | 需要创建飞书文档/写知识库 | `feishu-delivery.md` |
| `DANGEROUS_OPS` | 涉及删除/外发/配置修改 | `dangerous-ops.md` |
| `SWARM` | 需要多代理并行或子代理协作 | `swarm-coordination.md` |
| `CONTEXT_PRESSURE` | context >50%（通过 session_status 检测） | `context-pressure.md` |
| `GROUP_CHAT` | 当前在群聊环境 | `group-chat.md` |
| `IMAGE_GEN` | 涉及生图任务 | `image-gen.md` |
| `MEMORY_OPS` | 用户说"记录"/需要写记忆 | `memory-ops.md` |
| `HEARTBEAT` | 收到心跳轮询 | `heartbeat.md` |
| `RECOVERY` | 检测到上下文压缩/session 以 summary 开头 | `recovery.md` |
| `CORRECTION` | 用户纠正了判断 | `correction.md` |

## 使用方式

每次收到用户消息后，在回复前先做信号扫描：

1. 扫描消息内容和当前上下文，匹配上述信号
2. 命中的信号对应的模块，从 `shared-memory/guidance/` 读取
3. 按模块指引执行，未命中的模块不加载

## 默认始终激活

以下规则无需信号触发，写在 AGENTS.md 核心层：

- 启动序列（读 SOUL/USER/memory-system/daily notes）
- WAL 协议（先写后答）
- 安全底线（不泄私、不外发未确认、trash > rm）
- 基本交互规则（中文、短句、不套话）

## 优先级

用户显式指令 > SOUL.md > AGENTS.md 核心层 > 信号模块 > 默认行为
