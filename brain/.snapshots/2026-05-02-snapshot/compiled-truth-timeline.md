# Compiled Truth + Timeline

> GBrain/GBrain 中每个页面最核心的结构设计：把"当前最准确的认知"和"历史证据日志"分开，一个不断重写，一个只追加。

## State
- **类型:** 知识管理框架 / 页面结构模式
- **来源:** Karpathy LLM Wiki 思想 → GBrain 工程实现
- **适用场景:** Agent 记忆系统、实体档案、人/公司/项目页面

## What It Is
每个 brain 页面分两部分，用水平线（`---`）分隔：

**上半部分（Compiled Truth）**
- 当前对实体最准确的认知
- 每次新信息进来，直接重写这一部分
- 从一句话 executive summary 开始
- 后面跟结构化的 State 字段、Open Threads、See Also 交叉引用
- 核心原则：知识要化合，不要堆积

**下半部分（Timeline）**
- 只追加，不修改
- 倒序排列（最新的在最前）
- 每条：日期 + 来源 + 发生了什么
- 当 open thread 被解决，移动到这里并附上结论

## 为什么这个设计是 killer feature
- **编译层预先做好功课**：不像 RAG 每次从零推导，Compiled Truth 已经把最新认知写好了
- **知识化合而不是堆积**：新信息进来直接重写上半部分，知识会演化
- **历史可追溯**：Timeline 是不可篡改的证据链，任何时候可以回查

## 与 OpenClaw 当前系统的对比
OpenClaw 的 memory/YYYY-MM-DD.md = 纯 Timeline（按时间堆积）
OpenClaw 的 MEMORY.md = 编译层，但没有"人/公司"维度，只有偏好/决策

最缺的：关于"人"的 Compiled Truth + Timeline

## 如何落地（对我们）
对每个重要关系人建一个页面：
```
# 人名

## State
- Role / Company / Relationship
- Key context（2-4 条当前最重要的事）

## What They Believe
- [Belief] — observed: [具体行为/说法] [来源: 日期]

---

## Timeline
- **YYYY-MM-DD** | [发生了什么] [来源: 谁，什么场景]
```

## See Also
- [[llm-wiki]]
- [[entity-detection]]

---

---

## Timeline
- **2026-04-13** | tech-explorer-agent 首次深度理解这层结构 [来源: GBrain 文章 + 本次对话]
- **2026-04-14** | 随 brain SCHEMA.md 建立，明确为 brain 的标准文件格式 [来源: tech-explorer-agent]
