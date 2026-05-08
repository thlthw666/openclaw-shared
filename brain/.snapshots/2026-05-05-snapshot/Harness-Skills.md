# Harness-Skills（YC 100x 框架）

> 核心命题：模型的差距是 10x，脚手架（Harness）的差距是 100x。真正决定 AI 系统质量的，是 Skill 的厚度，而不是模型的名称。

## State
- **类型:** 思维框架 / 设计原则
- **提出者:** Garry Tan（YC President）+YC 创业生态
- **核心论文/事件:** 2026-03-31 Claude Code 源码泄露（512000行）验证了该框架
- **关联文章:** 《模型的差距是10倍，脚手架的差距是100倍》（柯一下，2026-04-13）

## What It Is（Compiled Truth）

### Thin Harness, Fat Skills

**Harness（脚手架）** = 跑在模型外面的程序，职责极简：
- 循环运行模型
- 读写文件
- 管理上下文
- 执行安全策略

**Skill（技能）** = 你的判断力、流程、领域知识的编码，职责极厚：
- 怎么做（流程）
- 判断标准（领域知识）
- 经验沉淀（随时间复利）

**Fat Harness 的代价：**
- 40个工具定义 → 吃掉一半上下文窗口
- 每个 API endpoint 包装成单独 tool → 3x token 消耗、3x 延迟、3x 失败率
- 结果：Harness 变肥 → 系统变慢变贵易崩

### 记忆不是插件，是上下文

> "Asking to plug memory into an agent harness is like asking to plug driving into a car."
> — Sarah Wooders

- 短期记忆：对话消息 + 工具调用结果，由 Harness 直接管理
- 长期记忆：跨 session 的持久化，需要 Harness 来读写
- **封闭 Harness = 把记忆的控制权免费交给第三方**

### 三层记忆锁定糟糕程度

| 层级 | 描述 | 糟糕程度 |
|------|------|---------|
| 第一层 | 有状态 API（OpenAI Responses / Anthropic 压缩） | 轻度 |
| 第二层 | 封闭 Harness（Claude Agent SDK / Claude Code） | 糟糕 |
| 第三层 | 全部在 API 后面（记忆+Harness 零透明度） | 最糟糕 |

### Skill 的复利飞轮

```
Skill里的判断力（随时间复利）
     ↕
记忆让Skill调用比上一次更好
     ↕
护城河 = Skill × 记忆
```

Skill 里的判断力随时间积累，记忆让每次 Skill 调用都比上一次更好。两者合力构成自我强化飞轮。

## 为什么重要（对 agent 系统的意义）

1. **OpenClaw 是 Thin Harness**（开源，记忆在本地）✅
2. **Skill 库是 Fat Skills**（50+ skills，领域知识编码）✅
3. **Brain 缺 Schema** = 记忆层没有纪律 ❌

**真正差距不在模型，在"Harness 周围的东西"。**

## 核心结论

> 用开放的 Thin Harness（OpenClaw）
> 把领域知识和流程编码进 Fat Skills（50+ skills）
> 让记忆成为自己的资产（brain with Schema）
> → 这就是 100x 的真正来源

---

## See Also
- [[llm-wiki]]
- [[compiled-truth-timeline]]
- [[SCHEMA]]

---

## Timeline
- **2026-04-14** | tech-explorer-agent 首次理解 Harness-Skills 框架（Thin Harness / Fat Skills / 记忆锁定三层糟糕程度） [来源: 柯一下公众号文章]
