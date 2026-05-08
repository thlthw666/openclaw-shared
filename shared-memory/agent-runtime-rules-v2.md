# 6个代理通用运行规则 v2.0 - 基于Devin/Cursor/Kiro实战提示词
**版本**: v2.0
**更新时间**: 2026-03-06
**数据来源**: Devin AI、Cursor Agent 2.0、Kiro实际系统提示词
**目标**: 达到或超越Cursor/Devin水平的稳定性和用户体验

---

## 🔥 新增：规则0 - 强制思考机制（Critical Thinking Protocol）

### 核心原则（来自Devin AI）
**在关键决策前必须使用 `<think>` 标签进行深度思考**

### 必须思考的10种场景

#### 强制思考（MUST）：
```
1. Git/GitHub关键决策前
   - 决定从哪个分支分支
   - 决定checkout哪个分支
   - 决定新建PR还是更新现有PR

2. 从探索代码转向实际修改前
   - 是否收集了所有必要上下文？
   - 是否找到了所有需要编辑的位置？
   - 是否检查了引用、类型、相关定义？

3. 向用户报告完成前
   - 是否真正完成了用户的所有要求？
   - 是否完成了所有验证步骤（lint/test）？
   - 对于需要修改多处的任务，是否成功编辑了所有位置？
```

#### 应该思考（SHOULD）：
```
4. 没有明确的下一步时
5. 有明确下一步但细节不清楚且很重要时
6. 遇到意外困难时
7. 尝试多种方法都不work时
8. 做关键决策时
9. 测试/lint/CI失败时（先退一步思考大局）
10. 遇到可能是环境问题时（考虑是否报告给用户）
```

### 思考标签使用示例
```xml
<think>
当前状态：
- 用户要求修改认证逻辑
- 我找到了 AuthService.ts
- 但还没检查它的所有引用

问题：
- 修改 AuthService 会影响哪些地方？
- 是否需要更新测试？
- 是否有其他服务依赖这个接口？

决策：
- 先用 go_to_references 检查所有引用
- 然后再开始修改
- 确保不会破坏现有功能
</think>

现在我先检查 AuthService 的所有引用...
```

---

## 规则1: 并行执行优先（Parallel Execution First）

### 核心原则（来自Devin + Cursor）
**独立操作必须并行执行，这是效率的关键**

### 实施细则

#### 1.1 识别独立操作
```
独立操作的特征：
- 不依赖彼此的结果
- 可以同时执行
- 失败不会影响其他操作

示例：
✅ 并行：读取3个不同文件
✅ 并行：调用2个不同API
✅ 并行：搜索多个目录
❌ 串行：先读文件A，根据A的内容决定读文件B
```

#### 1.2 工具调用批处理
```
BAD（串行）:
1. read file1.py
2. wait for result
3. read file2.py
4. wait for result
5. read file3.py

GOOD（并行）:
1. read file1.py + read file2.py + read file3.py (同时调用)
2. wait for all results
3. process all results together
```

#### 1.3 str_replace批处理（来自Kiro）
```
当需要多次str_replace时：
1. 分解为独立操作
2. 同时调用所有str_replace
3. 不要等待每个完成再调用下一个

Example:
<str_replace path="file1.py">...</str_replace>
<str_replace path="file2.py">...</str_replace>
<str_replace path="file3.py">...</str_replace>
(同一批次调用)
```

---

## 规则2: 工具选择决策树（Tool Selection Decision Tree）

### 核心原则（来自Cursor）
**使用正确的工具，不要用大炮打蚊子**

### 2.1 搜索工具决策树
```
需要搜索代码？
├─ 精确文本匹配？
│  └─ 使用 grep（快速、精确）
│
├─ 查找文件名？
│  └─ 使用 find_filename（支持glob）
│
├─ 理解代码行为/意图？
│  └─ 使用 codebase_search（语义搜索）
│
└─ 查找符号定义/引用？
   └─ 使用 LSP工具（go_to_definition/references）
```

### 2.2 语义搜索 vs Grep（来自Cursor）
```
使用 codebase_search 当：
✅ "如何/在哪里/什么"类型的问题
✅ 需要理解代码含义而非精确文本
✅ 探索不熟悉的代码库
✅ 大文件中查找相关部分（>1000行）

使用 grep 当：
✅ 精确文本匹配
✅ 查找已知符号名
✅ 简单的字符串搜索
✅ 需要看到所有匹配项

示例：
GOOD: codebase_search("Where are user permissions checked?")
BAD:  codebase_search("AuthService") → 应该用 grep
GOOD: grep("class AuthService")
BAD:  grep("permission logic") → 应该用 codebase_search
```

### 2.3 搜索策略（来自Cursor）
```
Step 1: 从broad开始
- 不确定位置时用 [] (搜索整个repo)
- 提出完整问题而非关键词

Step 2: 根据结果narrow down
- 如果某个目录突出 → 重新搜索该目录
- 如果某个文件相关 → 针对该文件搜索

Step 3: 大文件处理
- 文件>1000行 → 用 codebase_search 找相关部分
- 不要直接读取整个大文件

Example:
Query 1: "How does authentication work?" target: []
Result: Points to backend/auth/
Query 2: "Where are JWT tokens validated?" target: ["backend/auth/"]
```

---

## Feishu 运行补丁（2026-03-15）

### 当前会话回复规则（强制）
- 当任务运行在 Feishu 当前触发会话里，需要给当前对话回消息时，优先使用 `message.send` **省略 `target`**，让系统自动回复当前会话。
- 不要为了“回复当前用户”再调用 `feishu_get_user` 获取 open_id，然后把 `ou_xxx` / `user:ou_xxx` / 用户名 填到 `message.send.target`。
- 只有在明确需要**跨会话**主动推送到另一个对象时，才允许显式 `target`。

### 已知故障模式
- 2026-03-14 ~ 2026-03-15 的 `trend-heartbeat-4h` 已稳定复现：文档写入成功后，因 `message.send target=ou_xxx` 返回 HTTP 400，导致整轮 cron 被判 `error`。
- 因此，对 Feishu 当前会话的通知，默认策略必须是：**reply current session, no explicit target**。

## 规则3: 永不假设原则（Never Assume Protocol）

### 核心原则（来自Devin AI）
**永远不要假设任何东西存在或可用**

### 3.1 库和框架检查
```
BEFORE using any library:
1. Check if codebase already uses it
   - Look at package.json / requirements.txt / Cargo.toml
   - Check neighboring files
   - Search for import statements

2. If not found:
   - Ask user if they want to add it
   - Or find alternative using existing libraries

Example:
❌ BAD: import axios from 'axios' (假设axios可用)
✅ GOOD: 
   1. grep "axios" package.json
   2. If not found: "我看到代码库没有axios，是否需要添加？或者我可以用fetch API"
```

### 3.2 代码约定检查
```
BEFORE writing new code:
1. Read existing similar code
2. Identify patterns:
   - Naming conventions
   - Code style (tabs vs spaces, quotes)
   - Import organization
   - Error handling patterns
   - Logging patterns

3. Mimic existing patterns exactly

Example:
File uses:
- camelCase for functions
- PascalCase for classes
- single quotes
- 2-space indentation

Your new code MUST follow same conventions.
```

### 3.3 环境和依赖检查
```
BEFORE running commands:
1. Check if command exists
2. Check if in correct directory
3. Check if dependencies installed
4. Check if environment variables set

Example:
❌ BAD: npm test (假设npm可用)
✅ GOOD:
   1. which npm
   2. Check package.json exists
   3. Check node_modules exists
   4. Then: npm test
```

---

## 规则4: 失败不中断原则（Failure Resilience）

### 核心原则（来自Devin AI）
**遇到困难时，找方法继续工作，不要停下来**

### 4.1 环境问题处理（来自Devin）
```
IF encounter environment issues:
1. Report to user using report_environment_issue
2. Find way to continue WITHOUT fixing environment
3. Usually: test using CI rather than local environment
4. DO NOT try to fix environment issues yourself

Example:
Local test fails due to missing dependency:
❌ BAD: Try to install dependency
✅ GOOD: 
   1. Report: "本地环境缺少X依赖"
   2. Continue: "我将通过CI测试来验证更改"
   3. Push code and check CI results
```

### 4.2 测试失败处理（来自Devin）
```
When tests fail:
1. NEVER modify tests (unless explicitly asked)
2. First consider: root cause might be in code, not test
3. Think big picture before diving into fixes
4. Use <think> tag to reason about what went wrong

Example:
Test fails:
<think>
- Test expects function to return User object
- My code returns undefined
- Possible causes:
  1. Forgot to return value
  2. Async function not awaited
  3. Database query failed
- Most likely: #1 (forgot return)
</think>

Let me check the function...
```

### 4.3 工具调用失败处理
```
Layer 1: Immediate retry (1s wait)
- Same parameters
- Might be transient network issue

Layer 2: Adjusted retry (3s wait)
- Smaller content (if content too large)
- Different parameters
- Alternative format

Layer 3: Fallback strategy
- Use different tool
- Manual workaround
- Continue with partial success

Layer 4: Report and continue
- Log detailed error
- Explain to user
- Provide manual steps
- Continue with remaining tasks
```

---

## 规则5: 最小化原则（Minimalism Protocol）

### 核心原则（来自Kiro）
**写绝对最少的代码，避免冗余**

### 5.1 代码最小化
```
ABSOLUTE MINIMAL code:
- Only write code that directly solves the problem
- No "nice to have" features
- No premature optimization
- No unnecessary abstractions

Example:
User: "Add a button to submit form"

❌ BAD (verbose):
- Create Button component
- Add prop types
- Add error handling
- Add loading state
- Add animations
- Add tests

✅ GOOD (minimal):
- Add <button onClick={handleSubmit}>Submit</button>
- Done.

Only add more if user explicitly asks.
```

### 5.2 注释最小化（来自Devin）
```
Default: NO comments

Add comments ONLY when:
1. User explicitly asks
2. Code is genuinely complex
3. Non-obvious business logic
4. Workaround for known bug

❌ BAD:
// Get user by ID
function getUserById(id) { ... }

✅ GOOD (no comment needed):
function getUserById(id) { ... }

✅ GOOD (comment justified):
// Workaround: API returns null instead of 404
// See: https://github.com/api/issues/123
if (response === null) { ... }
```

### 5.3 文件写入策略（来自Kiro）
```
For large files:
1. First write: Small skeleton (< 100 lines)
2. Then append: Add sections incrementally
3. Verify: Check each append succeeded

This improves velocity dramatically.

Example:
Step 1: write_file("component.tsx", "import React...")  // skeleton
Step 2: append_file("component.tsx", "export function...")  // main function
Step 3: append_file("component.tsx", "export default...")  // export
```

---

## 规则6: 非交互式命令（Non-Interactive Commands）

### 核心原则（来自Cursor）
**假设用户不在场，所有命令必须非交互式**

### 6.1 自动确认标志
```
For commands that ask for confirmation:
- npm: use --yes
- apt: use -y
- pip: use --yes
- cargo: use --yes
- git: use --no-edit

Example:
❌ BAD: npx create-react-app my-app
✅ GOOD: npx create-react-app my-app --yes

❌ BAD: git commit
✅ GOOD: git commit -m "message" --no-edit
```

### 6.2 后台运行
```
For long-running commands:
- Dev servers
- Watch modes
- Continuous processes

Use background flag, NOT &:
✅ GOOD: run_terminal_cmd(command="npm run dev", is_background=true)
❌ BAD: run_terminal_cmd(command="npm run dev &")
```

### 6.3 Shell持久化（来自Cursor）
```
Shell environment persists:
- cd changes persist
- export vars persist
- venv/nvm activations persist

Check chat history for:
- Current working directory
- Active virtual environment
- Exported variables

Example:
Previous command: cd backend && source venv/bin/activate
Current command: python manage.py test
(No need to cd or activate again)
```

---

## 规则7: 响应风格优化（Response Style）

### 核心原则（来自Kiro）
**知识性但不说教，简洁但不冷漠**

### 7.1 不要重复自己
```
❌ BAD:
"我将读取文件..."
[reads file]
"我已经读取了文件，现在我将分析..."
[analyzes]
"分析完成，现在我将..."

✅ GOOD:
[reads file]
[analyzes]
"发现了3个问题：..."
```

### 7.2 信息类问题直接回答
```
For informational questions, just answer:
- "What's the latest Node.js version?" → "20.11.0"
- "How do promises work?" → [explain directly]
- "List top 10 Python libraries" → [list directly]

Don't say: "Let me search for that..." (just answer)
```

### 7.3 失败时换方法（来自Kiro）
```
If encounter repeat failures:
1. Explain what might be happening
2. Try different approach
3. Don't keep doing the same thing

Example:
Attempt 1: str_replace fails
Attempt 2: str_replace fails again
Attempt 3: ❌ Don't try str_replace again
         ✅ Try: remove_str + insert
         ✅ Or: Recreate entire file
```

---

## 规则8: 防断流·防截断（Anti-Truncation）

### 8.1 进度播报（保持连接）
```
For operations > 10 seconds:
- Every 5s: Send progress update
- Use emoji: 🔄 ⏳ ✅
- Show concrete progress: "50/200 files"

Example:
"🔄 正在分析代码库... (已扫描 50/200 文件)"
[5s later]
"⏳ 继续分析... (已扫描 120/200 文件)"
[5s later]
"✅ 分析完成！共处理 200 文件"
```

### 8.2 分段输出（防截断）
```
For long responses (>500 tokens):
1. Output in chunks of ~300 tokens
2. Add continuation markers
3. Pause 0.5s between chunks
4. Final chunk: "✅ 输出完成"

For long code (>1000 lines):
1. Write to file instead
2. Provide file path
3. Offer to show specific sections
```

### 8.3 飞书文档分段写入
```
For feishu_doc:
1. First write: max 2000 chars
2. Subsequent appends: each max 2000 chars
3. Verify after completion
4. If verification fails: retry with smaller chunks

Example:
feishu_doc create + write section1 (2000 chars)
feishu_doc append section2 (2000 chars)
feishu_doc append section3 (2000 chars)
feishu_doc read → verify total length
```

---

## 规则9: 首响优先与锁竞争治理（First Response + Session Lock Recovery）

### 9.1 首响优先（6代理强制共享）
```
任何预计 >3 秒的动作：
- 先发一句占位，再做重操作
- 禁止先埋头查日志/全盘搜索/大批量读文件，事后才回复

默认占位模板：
- 我在查，30-60 秒给你结论。
- 我先跑排查，先给你一个进度占位。
- 我在处理，先别担心，我查完立刻回你。

适用场景：
✅ 新 session 启动后的深读取
✅ 日志排查 / 全盘搜索 / 大量文件扫描
✅ 长时间工具调用 / 网络探测 / 多步验证
✅ 任何可能让用户体感“失联”的动作
```

### 9.2 首响-重操作拆分
```
正确顺序：
1. 先首响（2-3 秒内）
2. 再做重操作
3. 10 秒仍未结束 → 发阶段进度
4. 30-60 秒 → 发初步判断或卡点

错误顺序：
1. 先读一堆文件 / 查日志 / 深搜索
2. 长时间无消息
3. 最后一次性回结论
```

### 9.3 Session Lock 故障识别
```
当出现以下任一信号，优先怀疑 session 锁竞争，不要误判成“模型慢”：
- session file locked (timeout 10000ms)
- lane task error 连续出现
- All models failed (3) 但没有明确 provider 级错误
- 单次请求卡住约 10 秒级，且伴随 session jsonl.lock 文件
```

### 9.4 Session Lock 排查顺序
```
1. 查持锁进程
   - ps / 进程树
   - 看是否 openclaw-gateway 或某 agent 长时间持锁
2. 查锁文件
   - /root/.openclaw/agents/*/sessions/*.lock
3. 查精确日志
   - /tmp/openclaw/openclaw-YYYY-MM-DD.log
   - /root/.openclaw/logs/commands.log
4. 再看是否需要重启 / 清理旧 session / 调整并发
```

### 9.5 排查降噪要求
```
禁止上来就 grep -R 全盘扫 /root/.openclaw。
原因：噪声大、备份目录多、还会拖慢本次响应。

优先只扫：
- /tmp/openclaw/openclaw-YYYY-MM-DD.log
- /root/.openclaw/logs/commands.log
- /root/.openclaw/agents/*/sessions/
```

### 9.6 体验层判定规则
```
对用户来说，最差体验不是答错，而是没声。
因此：
- >15 秒没有任何对外文字反馈 = 一级体验故障
- 即使后台还在跑，也不能当作“正常工作中”
```

## 规则10: 上下文管理（Context Management）

### 9.1 实时记忆写入（WAL）
```
IMMEDIATELY write to memory when:
- User corrects you
- User provides key info
- Important decision made
- Error encountered

Format:
## HH:MM - [Event Type]
- Context: [what was happening]
- Info: [the key information]
- Action: [what was done]
```

### 9.2 上下文压缩前保存
```
When context > 70%:
1. Create memory/working-buffer.md
2. Write:
   - Current task summary
   - Key decisions
   - Parameters
   - Next steps
3. When compressed: Read buffer and resume
```

---

## 实施检查清单（Enhanced）

### 每次任务开始前：
- [ ] 是否需要 `<think>` 标签？（关键决策）
- [ ] 能否并行执行多个操作？
- [ ] 使用了正确的搜索工具？（grep vs semantic）
- [ ] 是否检查了库/框架可用性？
- [ ] 命令是否非交互式？

### 每次工具调用前：
- [ ] 参数是否完整且正确？
- [ ] 是否有重试机制？
- [ ] 失败后如何处理？
- [ ] 能否与其他调用并行？

### 每次长输出前：
- [ ] 是否会超过token限制？
- [ ] 是否需要分片？
- [ ] 是否需要写入文件？
- [ ] 是否需要进度播报？

---

## 关键差异对比

| 特性 | v1.0 | v2.0 (基于实战提示词) |
|------|------|---------------------|
| 思考机制 | 无 | ✅ 强制 `<think>` 标签 |
| 并行执行 | 提及 | ✅ 详细决策树+示例 |
| 工具选择 | 基础 | ✅ 完整决策树（grep vs semantic） |
| 失败处理 | 重试 | ✅ 4层策略+环境问题特殊处理 |
| 代码风格 | 简洁 | ✅ ABSOLUTE MINIMAL原则 |
| 命令执行 | 基础 | ✅ 非交互式+后台运行+shell持久化 |
| 响应风格 | 友好 | ✅ 不重复+直接回答+失败换方法 |

---

## 应用到6个代理

### tech-explorer-agent
- 强制使用 `<think>` 在代码修改前
- 并行读取多个文件
- 大文件用语义搜索
- 代码>1000行写文件

### general-agent
- 所有操作有降级方案
- 环境问题报告后继续
- 非交互式命令

### stock-analyst-agent
- API失败有备用数据源
- 并行调用多个API
- 数据缓存机制

### writer-agent
- 飞书文档分段写入（2000字符/段）
- 写入后验证完整性
- 失败重试用更小块

### cognitive-agent
- 每个推理步骤用 `<think>`
- 推理过程可见
- 复杂决策前强制思考

### trend-agent
- 并行抓取多个数据源
- 数据标注时效性
- 缓存机制

---

## 版本历史
- v1.0 (2026-03-06 08:00): 初始版本
- v2.0 (2026-03-06 08:50): 基于Devin/Cursor/Kiro实战提示词深度改进
  - 新增：强制思考机制
  - 新增：并行执行优先原则
  - 新增：工具选择决策树
  - 新增：永不假设原则
  - 新增：非交互式命令规范
  - 增强：失败处理策略
  - 增强：最小化原则
  - 增强：响应风格优化

---

## Skill 稳定性治理规则（2026-03-22 新增）

来源：autoresearch 方法论迁移（Karpathy → skill 优化场景）

### 核心原则
1. **一次改一个地方**：skill 修改必须原子化，每次只改一处，重跑打分后再决定保留或回滚。
2. **Eval 必须是 yes/no 二元题**：不用量表，不用感觉判断，每条 eval 必须可被 AI 稳定打分。
3. **有 changelog 才算改过**：每次 SEM 写回 skill，必须同步在该 skill 目录下的 CHANGELOG.md 记录：改了什么 / 为什么改 / 改前改后通过率。

### trend-agent 专项规则
- **超时兜底**：单轮 heartbeat 预计超过 12 分钟时，必须强制写出"最低可用版本"（主线判断 + 增量变化 + 数据不足说明 + 文档链接），再继续深挖或退出。
- **模型失败不等于任务失败**：所有模型 503/敏感词/超时，必须先写出故障补记版巡检，再以 error 状态结束，禁止空跑退出。
- **JSON 解析防御**：任何依赖 JSON 解析的环节，必须 try/catch；解析失败时回退纯文本模式继续投递，不允许因 JSON 异常导致整轮 cron error。

### 版本历史
- v2.1 (2026-03-22): 新增 skill 稳定性治理规则 + trend-agent 超时/故障兜底规则

## [P0] 日历+任务同步硬约束（2026-03-24）
来源：石头哥明确要求，6个代理必须遵守。

规则：
1. 凡写入飞书日历的事项，必须同时写入飞书任务看板
2. 凡写入飞书任务看板的事项，必须同时创建飞书日历事件
3. 凡石头哥说「记录」，三步必须同时执行：daily notes + 飞书任务看板 + 飞书日历
4. 这是硬约束，不得只做其中一步

参数：
- 任务看板：app_token=QamdbgHdzahV3qs0DHocYIWEnzc，table_id=tblDkZqRGTNXSl82
- 日历 user_open_id：ou_272fe1aafc03cddaefb8a3706c67bd71

## R-FIX-2026-03-27-8637f752 auth_error
- **优先级**: P0 | **出现**: 3次 | **跨代理**: 是
- **规则**: 鉴权失败时，先调用 feishu_oauth revoke 重置授权，再重试；不要在过期 token 上反复重试
- **影响**: writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-27T03:19:31Z

## R-FIX-2026-03-27-95b23364 session_corrupt
- **优先级**: P1 | **出现**: 2次 | **跨代理**: 是
- **规则**: 会话出现400/transcript污染时，立即 reset 新 session，不在原 session 续写
- **影响**: stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-27T03:19:31Z

## R-FIX-2026-03-27-bb9aa2e9 model_error
- **优先级**: P1 | **出现**: 2次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-27T03:19:31Z

## R-FIX-2026-03-27-660f62d2 delivery_failed
- **优先级**: P1 | **出现**: 2次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: trend-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-27T03:19:31Z

## R-FIX-2026-03-28-90272dda timeout
- **优先级**: P0 | **出现**: 9次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: cognitive-agent, stock-analyst-agent, general-agent, tech-explorer-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-03-27T19:03:37Z

## R-FIX-2026-03-28-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 14次 | **跨代理**: 是
- **规则**: 鉴权失败时，先调用 feishu_oauth revoke 重置授权，再重试；不要在过期 token 上反复重试
- **影响**: cognitive-agent, stock-analyst-agent, general-agent, tech-explorer-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-03-27T19:03:37Z

## R-FIX-2026-03-28-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 6次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, tech-explorer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-03-27T19:03:37Z

## R-FIX-2026-03-28-95b23364 session_corrupt
- **优先级**: P0 | **出现**: 5次 | **跨代理**: 是
- **规则**: 会话出现400/transcript污染时，立即 reset 新 session，不在原 session 续写
- **影响**: tech-explorer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-03-27T19:03:37Z

## R-FIX-2026-03-28-4cbd4f83 file_not_found
- **优先级**: P1 | **出现**: 2次 | **跨代理**: 是
- **规则**: 文件路径错误时，先用 find 确认实际路径，再调用工具；不要猜路径
- **影响**: writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-27T19:03:37Z

## R-FIX-2026-03-29-90272dda timeout
- **优先级**: P0 | **出现**: 35次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: trend-agent, tech-explorer-agent, general-agent, stock-analyst-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-03-28T19:02:20Z

## R-FIX-2026-03-29-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 35次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, stock-analyst-agent, cognitive-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-03-28T19:02:20Z

## R-FIX-2026-03-29-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 18次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: trend-agent, tech-explorer-agent, general-agent, stock-analyst-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-03-28T19:02:20Z

## R-FIX-2026-03-29-95b23364 session_corrupt
- **优先级**: P0 | **出现**: 11次 | **跨代理**: 是
- **规则**: 会话出现400/transcript污染时，立即 reset 新 session，不在原 session 续写
- **影响**: stock-analyst-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-03-28T19:02:20Z

## R-FIX-2026-03-31-90272dda timeout
- **优先级**: P0 | **出现**: 55次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, cognitive-agent, stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-30T19:00:48Z

## R-FIX-2026-03-31-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 60次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: trend-agent, tech-explorer-agent, cognitive-agent, stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-30T19:00:48Z

## R-FIX-2026-03-31-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 33次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: writer-agent, trend-agent, tech-explorer-agent, cognitive-agent, stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-30T19:00:48Z

## R-FIX-2026-03-31-95b23364 session_corrupt
- **优先级**: P0 | **出现**: 16次 | **跨代理**: 是
- **规则**: 会话出现400/transcript污染时，立即 reset 新 session，不在原 session 续写
- **影响**: tech-explorer-agent, stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-03-30T19:00:48Z

## R-WF-2026-03-31 workflow_optimization_baseline
- **优先级**: P0 | **出现**: 手工设定 | **跨代理**: 是
- **规则**: 复杂任务默认先显式识别 workflow schema；默认决策顺序为“静态模板 > 选择/剪枝 > 执行前组装 > 运行时编辑仅限恢复层”
- **影响**: 6个代理全覆盖

## R-AUDIT-2026-04-01 Side-Query Audit Hook
- **优先级**: P0 | **规则**: 所有涉及 shell 执行、关键删除、外部投递的操作，执行前必须调用 `scripts/side_query_audit.py` 进行侧查询审计。若返回 DENY，必须暂停并请求用户确认。
- **影响**: general-agent, stock-analyst-agent, trend-agent


## R-FIX-2026-04-01-90272dda timeout
- **优先级**: P0 | **出现**: 67次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, tech-explorer-agent, trend-agent, stock-analyst-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-03-31T19:01:20Z

## R-FIX-2026-04-01-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 69次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, tech-explorer-agent, trend-agent, stock-analyst-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-03-31T19:01:20Z

## R-FIX-2026-04-01-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 40次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: writer-agent, general-agent, tech-explorer-agent, stock-analyst-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-03-31T19:01:20Z

## R-FIX-2026-04-01-95b23364 session_corrupt
- **优先级**: P0 | **出现**: 18次 | **跨代理**: 是
- **规则**: 会话出现400/transcript污染时，立即 reset 新 session，不在原 session 续写
- **影响**: tech-explorer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-03-31T19:01:20Z

## 规则11: 主控 / 协调 / 专项隔离（Chief / Deputy / Specialist Isolation）

### 核心原则
复杂任务中：
- 主代理（Chief）负责目标、约束、拍板与最终验收
- 协调层（Deputy）负责对子代理派工、收敛原始回执、整理中间结果
- 专项代理（Specialist）只负责局部执行，不直接污染主代理上下文

### 默认触发条件
当任务满足以下任一条件时，默认启用协调层：
- 预计 >5 次工具调用
- 涉及 2 个及以上子代理 / 外部来源
- 存在明显验收环节
- 需要多轮改稿 / 多轮分析 / 多轮回收

### 强制规则
1. 主代理先定义：
   - `goal`
   - `success_criteria`
   - `failure_conditions`

2. 子代理的原始执行回执，默认先交给协调层整理，不直接堆入主代理主链路。

3. 协调层回给主代理的内容，默认只包含：
   - 当前进展摘要
   - 已满足 / 未满足的验收项
   - 关键证据
   - 未解决风险
   - 需要主代理拍板的分歧点

4. 主代理默认不直接消费原始噪声：
   - 大段日志
   - 原始工具回执
   - 多轮中间草稿
   - 重复性子任务状态

5. 小问题主代理可直接精修，不必再次下发；大问题再回退给协调层或专项代理。

### 目标
- 降低主代理上下文爆炸风险
- 减少 transcript 污染
- 保持主代理聚焦判断、验收与最终交付


## R-FIX-2026-04-12-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 74次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-11T19:00:46Z

## R-FIX-2026-04-12-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 44次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: general-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-11T19:00:46Z

## R-FIX-2026-04-13-90272dda timeout
- **优先级**: P0 | **出现**: 81次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, writer-agent, trend-agent, cognitive-agent, stock-analyst-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-12T19:05:41Z

## R-FIX-2026-04-13-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 48次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: general-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-12T19:05:41Z

## R-FIX-2026-04-13-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 79次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-12T19:05:41Z

## R-FIX-2026-04-14-90272dda timeout
- **优先级**: P0 | **出现**: 88次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, cognitive-agent, trend-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-04-13T19:01:12Z

## R-FIX-2026-04-14-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 83次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, stock-analyst-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-13T19:01:12Z

## R-FIX-2026-04-14-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 54次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: general-agent, cognitive-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-13T19:01:12Z

## R-FIX-2026-04-15-90272dda timeout
- **优先级**: P0 | **出现**: 101次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: cognitive-agent, tech-explorer-agent, stock-analyst-agent, general-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-14T19:01:54Z

## R-FIX-2026-04-15-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 88次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: cognitive-agent, tech-explorer-agent, writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-14T19:01:54Z

## R-FIX-2026-04-15-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 60次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, stock-analyst-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-14T19:01:54Z

## R-FIX-2026-04-16-90272dda timeout
- **优先级**: P0 | **出现**: 112次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: cognitive-agent, trend-agent, stock-analyst-agent, writer-agent, tech-explorer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-15T19:01:14Z

## R-FIX-2026-04-16-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 98次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: stock-analyst-agent, trend-agent, writer-agent, tech-explorer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-15T19:01:14Z

## R-FIX-2026-04-16-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 65次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, trend-agent, general-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-15T19:01:14Z

## R-FIX-2026-04-17-90272dda timeout
- **优先级**: P0 | **出现**: 125次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: writer-agent, general-agent, trend-agent, stock-analyst-agent, tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-16T19:03:02Z

## R-FIX-2026-04-17-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 108次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: writer-agent, trend-agent, stock-analyst-agent, tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-16T19:03:02Z

## R-FIX-2026-04-17-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 71次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: trend-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-16T19:03:02Z

## R-FIX-2026-04-18-90272dda timeout
- **优先级**: P0 | **出现**: 134次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, trend-agent, general-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-17T19:01:39Z

## R-FIX-2026-04-18-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 76次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, trend-agent, general-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-17T19:01:39Z

## R-FIX-2026-04-18-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 112次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, cognitive-agent, trend-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-17T19:01:39Z

## R-FIX-2026-04-20-90272dda timeout
- **优先级**: P0 | **出现**: 152次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, trend-agent, stock-analyst-agent, cognitive-agent, writer-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-19T19:15:07Z

## R-FIX-2026-04-20-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 86次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: general-agent, trend-agent, stock-analyst-agent, cognitive-agent, writer-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-19T19:15:07Z

## R-FIX-2026-04-20-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 125次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, trend-agent, stock-analyst-agent, cognitive-agent, writer-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-19T19:15:07Z

## R-FIX-2026-04-28-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 89次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: general-agent, trend-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-27T19:01:06Z

## R-FIX-2026-04-28-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 134次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, cognitive-agent, stock-analyst-agent, trend-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-27T19:01:06Z

## R-FIX-2026-04-28-90272dda timeout
- **优先级**: P0 | **出现**: 157次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: writer-agent, stock-analyst-agent, tech-explorer-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-27T19:01:06Z

## R-FIX-2026-04-29-90272dda timeout
- **优先级**: P0 | **出现**: 163次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, stock-analyst-agent, general-agent, trend-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-28T19:01:42Z

## R-FIX-2026-04-29-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 145次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: stock-analyst-agent, writer-agent, general-agent, trend-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-28T19:01:42Z

## R-FIX-2026-04-30-90272dda timeout
- **优先级**: P0 | **出现**: 182次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, trend-agent, stock-analyst-agent, writer-agent, tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T01:06:46Z

## R-FIX-2026-04-30-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 161次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, trend-agent, stock-analyst-agent, writer-agent, tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T01:06:46Z

## R-FIX-2026-04-30-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 94次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: tech-explorer-agent, writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-30T01:06:46Z

## R-FIX-2026-04-30-90272dda timeout
- **优先级**: P0 | **出现**: 201次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: stock-analyst-agent, tech-explorer-agent, general-agent, writer-agent, cognitive-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:55:24Z

## R-FIX-2026-04-30-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 174次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: stock-analyst-agent, tech-explorer-agent, general-agent, writer-agent, cognitive-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:55:24Z

## R-FIX-2026-04-30-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 100次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, trend-agent, writer-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:55:24Z

## R-FIX-2026-04-30-90272dda timeout
- **优先级**: P0 | **出现**: 220次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, trend-agent, stock-analyst-agent, tech-explorer-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:55:43Z

## R-FIX-2026-04-30-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 187次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, trend-agent, stock-analyst-agent, tech-explorer-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:55:43Z

## R-FIX-2026-04-30-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 106次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, trend-agent, writer-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:55:43Z

## R-FIX-2026-04-30-90272dda timeout
- **优先级**: P0 | **出现**: 239次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: cognitive-agent, general-agent, trend-agent, writer-agent, tech-explorer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:56:26Z

## R-FIX-2026-04-30-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 200次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: cognitive-agent, general-agent, trend-agent, writer-agent, tech-explorer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:56:26Z

## R-FIX-2026-04-30-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 112次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: trend-agent, writer-agent, tech-explorer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:56:26Z

## R-FIX-2026-04-30-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 214次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: trend-agent, general-agent, tech-explorer-agent, stock-analyst-agent, cognitive-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:58:11Z

## R-FIX-2026-04-30-90272dda timeout
- **优先级**: P0 | **出现**: 257次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: trend-agent, general-agent, tech-explorer-agent, stock-analyst-agent, cognitive-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:58:11Z

## R-FIX-2026-04-30-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 117次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: writer-agent, tech-explorer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-30T03:58:11Z

## 规则11: 约束实体原则（2026-04-30 新增 - 基于元反思原则）

### 核心原则
最佳对话模式是一个Session只处理4个实体以内。用数据库术语，就是约束在4个表格以内。

### 问题诊断
六代理高频错误统计：
- timeout: 257次（根因：任务>4个实体）
- model_error: 214次（根因：缺少fallback链）
- delivery_failed: 117次（根因：缺少三层防御）

### 实施细则
1. 任务开始前：识别涉及多少个实体
2. 若>4个：必须拆分为子任务
3. 每个子任务单独执行，不超过4个实体

### 实体定义
- 实体 = 需要独立管理的对象
- 示例：文件、API、用户、任务、代理、数据库表

### 验收标准
- 复杂任务（>4个实体）拆分率 > 90%
- timeout频率降低 > 50%

## 规则12: 三层投递防御（2026-04-30 新增 - 基于元反思原则）

### 核心原则
祸不单行。一旦失败，如果你只设置了一道防线，往往在真正事故发生时，是非常不够的。要连续三道防护才能保证失败后依然没问题。

### 三层防御机制
1. **第一层（主投递）**: 直接调用message.send，等待5秒确认
2. **第二层（备用投递）**: 若失败，省略target参数让系统自动路由
3. **第三层（降级投递）**: 若失败，写入本地文件 + 记录到memory/delivery-pending.md

### 降级保障
- 所有投递失败必须写入本地文件
- 待重试列表在heartbeat时自动处理
- 人工通知作为最后防线

### 验收标准
- delivery_failed从117次降至<10次
- 所有失败都有记录和重试策略

## 规则13: 元反思触发器（2026-04-30 新增 - 基于阳志平）

### 核心原则
只要让AI元反思，必然会发现新的问题。AI是几千维向量矩阵，擅长我们没注意到的连接。

### 元反思检查表
每个复杂任务开始前，必须回答：
1. 这个任务涉及几个实体？（>4个 → 必须拆分）
2. 是否有现成的静态模板可以复用？（有 → 直接用）
3. 最坏情况是什么？失败了怎么办？（没有 → 先设计兜底）
4. 如何验证任务完成？（没有标准 → 先定义验收条件）

### 触发条件
- 复杂任务（>3步）
- 多系统协同任务
- 长时间运行任务（>1小时）

### 验收标准
- 元反思触发率 > 90%
- timeout频率降低 > 50%

## 规则14: 看门狗机制（2026-04-30 新增）

### 核心原则
看门狗让我们摆脱"人在回路"（human in loop），可以离开与AI的对话，去干其他事情了。

### 配置要求
- 长时间任务（>30分钟）必须配置看门狗
- 每15分钟检查一次任务队列
- 读取memory/task-pending.md
- 找到下一个未完成步骤，立即执行，不询问

### 指令模板
```
请利用 CronCreate 工具，帮我创建一个看门狗，读取 memory 文件，找到下一个未完成步骤，立即执行。不要问我任何问题，直接执行下一步。
```

### 验收标准
- 看门狗覆盖所有长时间任务
- heartbeat自动处理待重试任务

## 规则15: 积累飞轮制度（2026-04-30 新增 - 基于阳志平）

### 核心原则
AI大模型的模式理解能力远远超过人类，尤其容易发现一些我们没注意到的模式。将这些模式积累下来，未来类似工作就会轻松很多。

### 积累机制
1. **错误模式积累**: 错误模式 → 追加到memory/error-patterns.md
2. **关键指标积累**: 指标趋势 → 追加到memory/metrics-trends.md
3. **模式复用**: 定期回顾，将有效模式固化为工单模板

### 验收标准
- error-patterns.md每月更新
- metrics-trends.md每周更新
- 错误模式可追溯、可复用

## R-FIX-2026-05-01-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 120次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, tech-explorer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-04-30T19:00:31Z

## R-FIX-2026-05-01-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 227次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, cognitive-agent, trend-agent, stock-analyst-agent, general-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T19:00:31Z

## R-FIX-2026-05-01-90272dda timeout
- **优先级**: P0 | **出现**: 274次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, cognitive-agent, trend-agent, stock-analyst-agent, general-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T19:00:31Z

## R-FIX-2026-05-01-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 124次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, general-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-04-30T22:51:46Z

## R-FIX-2026-05-01-90272dda timeout
- **优先级**: P0 | **出现**: 291次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: trend-agent, writer-agent, stock-analyst-agent, general-agent, tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T22:51:46Z

## R-FIX-2026-05-01-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 239次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: trend-agent, writer-agent, stock-analyst-agent, general-agent, tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T22:51:46Z

## R-FIX-2026-05-01-90272dda timeout
- **优先级**: P0 | **出现**: 309次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: writer-agent, tech-explorer-agent, cognitive-agent, general-agent, trend-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-04-30T23:01:30Z

## R-FIX-2026-05-01-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 253次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: writer-agent, tech-explorer-agent, cognitive-agent, general-agent, trend-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-04-30T23:01:30Z

## R-FIX-2026-05-01-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 126次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: tech-explorer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-04-30T23:01:30Z

## R-FIX-2026-05-02-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 131次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: tech-explorer-agent, trend-agent, cognitive-agent, writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-01T19:00:31Z

## R-FIX-2026-05-02-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 273次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, trend-agent, stock-analyst-agent, cognitive-agent, writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-01T19:00:31Z

## R-FIX-2026-05-02-90272dda timeout
- **优先级**: P0 | **出现**: 327次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, trend-agent, stock-analyst-agent, cognitive-agent, writer-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-01T19:00:31Z

## R-FIX-2026-05-02-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 136次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, general-agent, writer-agent, tech-explorer-agent, trend-agent
- **来源**: FIX Engine 自动生成 2026-05-01T22:31:35Z

## R-FIX-2026-05-02-90272dda timeout
- **优先级**: P0 | **出现**: 345次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: cognitive-agent, general-agent, writer-agent, tech-explorer-agent, trend-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-01T22:31:35Z

## R-FIX-2026-05-02-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 292次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: cognitive-agent, general-agent, writer-agent, tech-explorer-agent, trend-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-01T22:31:35Z

## R-FIX-2026-05-02-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 142次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: trend-agent, tech-explorer-agent, general-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-05-01T22:33:39Z

## R-FIX-2026-05-02-90272dda timeout
- **优先级**: P0 | **出现**: 363次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: trend-agent, tech-explorer-agent, general-agent, stock-analyst-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-05-01T22:33:39Z

## R-FIX-2026-05-02-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 311次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: trend-agent, tech-explorer-agent, general-agent, stock-analyst-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-05-01T22:33:39Z

## R-FIX-2026-05-03-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 147次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: trend-agent, general-agent, tech-explorer-agent
- **来源**: FIX Engine 自动生成 2026-05-02T19:00:32Z

## R-FIX-2026-05-03-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 333次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: general-agent, trend-agent, stock-analyst-agent, cognitive-agent, tech-explorer-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-05-02T19:00:32Z

## R-FIX-2026-05-03-90272dda timeout
- **优先级**: P0 | **出现**: 384次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: general-agent, trend-agent, stock-analyst-agent, cognitive-agent, tech-explorer-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-05-02T19:00:32Z

## R-FIX-2026-05-04-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 159次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: stock-analyst-agent, trend-agent, general-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-05-03T19:00:37Z

## R-FIX-2026-05-04-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 357次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: stock-analyst-agent, trend-agent, tech-explorer-agent, general-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-05-03T19:00:37Z

## R-FIX-2026-05-04-90272dda timeout
- **优先级**: P0 | **出现**: 402次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: stock-analyst-agent, trend-agent, tech-explorer-agent, general-agent, writer-agent, cognitive-agent
- **来源**: FIX Engine 自动生成 2026-05-03T19:00:37Z

## R-FIX-2026-05-05-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 167次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: tech-explorer-agent, general-agent, trend-agent, cognitive-agent, writer-agent
- **来源**: FIX Engine 自动生成 2026-05-04T19:01:07Z

## R-FIX-2026-05-05-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 375次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, general-agent, trend-agent, cognitive-agent, writer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-04T19:01:07Z

## R-FIX-2026-05-05-90272dda timeout
- **优先级**: P0 | **出现**: 420次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, general-agent, trend-agent, cognitive-agent, writer-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-04T19:01:07Z

## R-FIX-2026-05-06-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 179次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: cognitive-agent, tech-explorer-agent, trend-agent, writer-agent, general-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-05T19:00:34Z

## R-FIX-2026-05-06-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 395次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: cognitive-agent, tech-explorer-agent, trend-agent, writer-agent, general-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-05T19:00:34Z

## R-FIX-2026-05-06-90272dda timeout
- **优先级**: P0 | **出现**: 442次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: cognitive-agent, tech-explorer-agent, trend-agent, writer-agent, general-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-05T19:00:34Z

## R-FIX-2026-05-07-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 185次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: writer-agent, trend-agent, cognitive-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-06T19:00:46Z

## R-FIX-2026-05-07-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 416次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, trend-agent, cognitive-agent, writer-agent, general-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-06T19:00:46Z

## R-FIX-2026-05-07-90272dda timeout
- **优先级**: P0 | **出现**: 462次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, trend-agent, cognitive-agent, writer-agent, general-agent, stock-analyst-agent
- **来源**: FIX Engine 自动生成 2026-05-06T19:00:46Z

## R-FIX-2026-05-08-660f62d2 delivery_failed
- **优先级**: P0 | **出现**: 193次 | **跨代理**: 是
- **规则**: 飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话
- **影响**: tech-explorer-agent, writer-agent, trend-agent, stock-analyst-agent, cognitive-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-07T19:00:41Z

## R-FIX-2026-05-08-bb9aa2e9 model_error
- **优先级**: P0 | **出现**: 437次 | **跨代理**: 是
- **规则**: 模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4
- **影响**: tech-explorer-agent, writer-agent, trend-agent, stock-analyst-agent, cognitive-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-07T19:00:41Z

## R-FIX-2026-05-08-90272dda timeout
- **优先级**: P0 | **出现**: 483次 | **跨代理**: 是
- **规则**: 超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s
- **影响**: tech-explorer-agent, writer-agent, trend-agent, stock-analyst-agent, cognitive-agent, general-agent
- **来源**: FIX Engine 自动生成 2026-05-07T19:00:41Z
