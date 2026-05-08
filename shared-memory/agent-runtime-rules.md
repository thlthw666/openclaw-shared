# Agent Runtime Rules（代理运行时规则）

## 目标
定义所有代理在运行时必须遵守的硬约束，确保系统稳定性和可预测性。

---

## R-RUNTIME-01 Context 85% 硬上限防护

### 触发条件
- Context 使用率 > 85%

### 强制动作
1. **立即停止执行**：不要再接收新输入，不要继续读取文件
2. **写入 working-buffer.md**：
   ```markdown
   ## Context 85% 中断记录
   - **中断时间**: YYYY-MM-DD HH:MM:SS
   - **已完成工作**: [简要摘要，不是完整历史]
   - **下一步计划**: [最小必要信息]
   - **阻塞原因**: [什么导致接近上限]
   - **关键实体**: [ID/URL/路径/token，最小必要信息]
   ```
3. **意图摘要代替历史**：写入记忆的是"意图摘要"，不是"完整历史"
4. **回复 HEARTBEAT_OK**：不要生成长篇汇报

### 恢复机制
- 中断后重启，只读 `working-buffer.md` 摘要，不重复读历史
- 避免"中断→重读历史→再次爆满"死循环

### 验证方式
```bash
# 每轮结束前检查
session_status

# 如果 > 85%:
#   1. 停止接收新输入
#   2. 写入 working-buffer.md
#   3. 回复 HEARTBEAT_OK
```

### 适用范围
所有六代理（general-agent, trend-agent, stock-analyst-agent, writer-agent, cognitive-agent, tech-explorer-agent）

---

## R-RUNTIME-02 批量文件操作分批限流

### 触发条件
- 预计处理 > 20 个文件

### 强制动作
1. **分批处理**：每批 ≤ 20 个文件
2. **限流**：批次间间隔 ≥ 2 秒
3. **上下文监控**：每批后检查 context 使用率，超 70% 立即停止
4. **spawn 子代理**：预计处理 > 50 个文件时，必须 spawn 子代理，不在主会话执行
5. **禁止全量加载**：禁止一次性读取所有文件到上下文

### 验证方式
```bash
# 执行前预估
find /path/to/files -name "*.md" | wc -l  # 文件总数

# 执行中监控
session_status  # 每批后检查 context 使用率

# 超限处理
if context > 70%:
  spawn 子代理继续处理
  主会话立即停止
```

### 适用场景
技能扫描、日志分析、文档批量处理、代码审查等所有批量文件操作

---

## R-RUNTIME-03 简约执行原则

### 核心规则
1. **第一次就选对方案**：不要层层 fallback，不要过度设计
2. **没被要求的不做**：不要顺手优化其他不相关的东西
3. **精确编辑**：改配置只改要求的，不要顺手改其他
4. **目标驱动**：给验收标准，不给步骤

### 自检问题
- 执行前问自己：这是用户要求的吗？
- 执行中问自己：这是最简单的方案吗？
- 执行后问自己：我做了多余的事吗？

### 适用范围
所有代理的所有任务

---

## R-RUNTIME-04 working-buffer.md 优先级（P0）

### 触发条件
- 用户说"继续"/"接着来"/"上次那个"
- 用户发送简短指令（如"？？"/"继续推进"）

### 强制动作
1. **先读 working-buffer.md**（如果存在）
2. 如果 working-buffer.md 存在 → 直接继续执行，不要召回历史记忆
3. 如果不存在 → 再读 `memory/YYYY-MM-DD.md`（今日任务）
4. 如果今日任务也没有 → 回复"当前无待办任务，需要我做什么？"
5. **禁止**：盲目召回历史记忆并重复汇报已完成任务

### 为什么需要这条规则
**问题**：
- 系统自动注入 `conversation history (from memory system)`
- 召回的是"完整任务记录"（包括已完成的部分）
- 模型无法区分"历史已完成"和"当前待继续"
- 导致重复汇报 5/1 已完成的任务

**解决**：
- working-buffer.md 是"当前待办"的唯一真相源
- 优先读取 working-buffer.md，不要依赖记忆召回

### 验证方式
```bash
# 用户说"继续"时
if [ -f working-buffer.md ]; then
  # 直接继续执行
  cat working-buffer.md
else
  # 检查今日任务
  cat memory/$(date +%Y-%m-%d).md
fi

# 不要执行 memory_search
```

### 适用范围
所有六代理

---

## R-RUNTIME-05 子代理执行进度心跳（P0）

### 触发条件
- spawn 子代理后，预计执行时间 > 5 分钟

### 强制动作
1. **spawn 后立即回复**："✅ 子代理已启动，正在执行 [任务名称]，预计 X 分钟完成"
2. **不要进入静默等待**：spawn 后不要调用 `sessions_yield`，继续响应用户
3. **用户发送新消息时**：
   - 如果是询问进度 → 回复"子代理仍在执行，预计还需 X 分钟"
   - 如果是新任务 → 正常处理新任务，不要等待子代理
4. **子代理完成后**：自动推送结果（push-based，不需要轮询）

### 为什么需要这条规则
**问题**：
- spawn 子代理后，主代理进入"静默等待"状态
- 用户继续发消息 → 主代理不响应
- 用户感觉"卡住了"

**解决**：
- spawn 后立即回复，告知用户"子代理在执行"
- 主代理继续响应用户，不要静默等待
- 子代理完成后自动推送结果

### 验证方式
```bash
# spawn 子代理后
sessions_spawn(...)
# 立即回复用户
echo "✅ 子代理已启动，预计 X 分钟完成"

# 不要调用 sessions_yield
# 继续响应用户消息
```

### 适用范围
所有六代理

---

---

## R-MEMORY-01 记忆共享判断（强制，2026-05-05）

### 触发条件
- 捕获记忆后（通过 MemOS Local 自动捕获或手动写入）

### 强制动作
1. **立即判断是否需要共享**：
   - **应该共享**：用户偏好、长期决策、技术栈选择、工作习惯、项目背景
   - **不应该共享**：单次任务的临时上下文、私密对话、敏感信息
2. **判断后立即调用 `memory_share`**：
   ```python
   memory_share(chunkId="...", target="agents")
   ```
3. **记录共享日志**：在 `memory/memory-share-log.md` 中记录共享操作

### 判断标准
| 类型 | 是否共享 | 示例 |
|------|----------|------|
| 用户偏好 | ✅ 共享 | "喜欢吃辣"、"偏好简洁代码" |
| 长期决策 | ✅ 共享 | "不再使用 X 技术栈"、"采用 Y 架构" |
| 工作习惯 | ✅ 共享 | "每天 22:00 复盘"、"优先用 API" |
| 项目背景 | ✅ 共享 | "正在开发 Z 系统"、"主要用户是 A" |
| 临时上下文 | ❌ 不共享 | "今天处理了 3 个文件"、"刚才查了 API" |
| 私密对话 | ❌ 不共享 | 涉及个人隐私、敏感信息 |

### 为什么需要这条规则
**问题**：
- MemOS Local 默认记忆是私有的
- 用户偏好（如"喜欢吃辣"）只存在于一个代理的本地记忆
- 其他代理无法访问，导致重复询问或推荐不符合偏好

**解决**：
- 捕获记忆后，立即判断是否需要共享
- 跨代理通用信息自动共享到所有代理

### 验证方式
```bash
# 捕获记忆后
memory_search "用户偏好"  # 找到 chunkId

# 判断是否需要共享
if [[ "$content" =~ "喜欢"|"偏好"|"习惯"|"决策" ]]; then
  memory_share(chunkId="...", target="agents")
fi

# 记录日志
echo "$(date): 共享记忆 $chunkId" >> memory/memory-share-log.md
```

### 适用范围
所有六代理（general-agent, trend-agent, stock-analyst-agent, writer-agent, cognitive-agent, tech-explorer-agent）

---

## 更新日志
- 2026-05-02: 创建文件，落地 Context 85% 硬上限防护 + 简约执行原则
- 2026-05-02: 新增 working-buffer.md 优先级 + 子代理执行进度心跳（解决"卡住"和"重复汇报"问题）
- 2026-05-05: 新增 R-MEMORY-01 记忆共享判断（解决用户偏好未共享问题）

## R-MEMOS-01: MemOS Local 降级保护（2026-05-02）

**触发条件**：`filterRelevant` 失败时

**降级逻辑**：
1. **第一次失败**：跳过过滤，注入所有记忆，但记录警告到 `memory/memos-filter-failed.log`
2. **第二次失败**：只注入最近 3 条记忆（减少注入量）
3. **第三次失败**：完全跳过记忆注入，只使用当前上下文

**熔断机制**：连续 3 次失败后，禁用 `auto-recall` 10 分钟

**实现方式**：
- 在 `auto-recall` 插件内部实现（需要 OpenClaw 官方支持）
- 或在 Agent 启动时检查 `memory/memos-filter-failed.log`，如果最近 10 分钟内有 3 次失败记录，跳过本次 `auto-recall`

**验收标准**：
- ccvibe 模型失败时，第一次注入所有记忆 + 警告
- 第二次只注入最近 3 条记忆
- 第三次完全跳过记忆注入
- 连续 3 次失败后，10 分钟内不再触发 `auto-recall`

---

## R-MEMOS-02: 上下文注入上限保护（2026-05-02）

**触发条件**：`auto-recall` 准备注入记忆时

**上限检查**：
1. 检查当前上下文使用率（通过 `session_status` 或内部 API）
2. 如果 > 70%：只注入最近 2 条记忆
3. 如果 > 85%：完全跳过记忆注入

**日志记录**：每次跳过注入时，记录到 `memory/recall-skip-log.md`

**实现方式**：
- 在 `auto-recall` 插件内部实现（需要 OpenClaw 官方支持）
- 或在 Agent 启动时检查上下文使用率，如果 > 85%，在 system prompt 中注入"禁止调用 memory_search"指令

**验收标准**：
- 上下文 > 70% 时，只注入最近 2 条记忆
- 上下文 > 85% 时，完全跳过记忆注入
- 每次跳过都记录到 `memory/recall-skip-log.md`

---

**说明**：
- 这两条规则需要 OpenClaw 官方在 `auto-recall` 插件中实现
- 在官方支持之前，Agent 可以通过检查日志和上下文使用率，手动跳过 `memory_search` 调用
- 六代理必须在 `AGENTS.md` 中引用这两条规则，确保启动时加载

---

## R-MEMOS-03: Agent 启动时手动降级检查（临时方案，2026-05-02）

**触发时机**：每次 Agent 启动时

**检查逻辑**：
1. 读取 `memory/memos-filter-failed.log`
2. 如果最近 10 分钟内有 ≥3 次 `filterRelevant failed` 记录
3. 在本次会话中**禁止调用 `memory_search`**
4. 在 system prompt 中注入："当前记忆系统不稳定，禁止调用 memory_search，只使用当前上下文"

**实现方式**：
- Agent 在 `AGENTS.md` 的"Every Session"章节中添加检查步骤
- 检查命令：`tail -100 memory/memos-filter-failed.log | grep -c "$(date -d '10 minutes ago' '+%Y-%m-%d %H:%M')"`
- 如果返回 ≥3，跳过本次 `auto-recall`

**验收标准**：
- `filterRelevant` 连续失败 3 次后，Agent 不再调用 `memory_search`
- 10 分钟后自动恢复

---

**说明**：这是临时方案，等待 OpenClaw 官方在 `auto-recall` 插件中实现 R-MEMOS-01 和 R-MEMOS-02。
