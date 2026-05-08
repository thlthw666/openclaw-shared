# 🚀 代理自主工作模式完整使用指南

## 核心理念

> **"Stop waiting for prompts. Keep working."**  
> **"停止等待提示，持续工作。"**

传统AI代理的问题：
- ❌ 在人类消息之间闲置
- ❌ Heartbeat只检查"有事吗？"然后回复`HEARTBEAT_OK`
- ❌ 工作在人类停止提示时停止
- ❌ 订阅限额（tokens/天）被浪费

**自主工作模式的解决方案**：
- ✅ 任务队列 - 总有工作可做
- ✅ 主动Heartbeat - 做工作，而不是检查工作
- ✅ 团队协作 - 代理间沟通和任务交接
- ✅ 持续运行 - 工作到token限额，然后休眠

---

## 📋 核心概念

### 1️⃣ 任务队列系统

**位置**: `tasks/QUEUE.md` ✅ **已创建**

**队列结构**:
```markdown
# 任务队列

## Ready (可以立即开始)
- [ ] 任务描述
- [ ] 另一个任务

## In Progress (进行中)
- [ ] @代理名: 正在做的任务

## Blocked (等待中)
- [ ] 任务 (等待: 原因)

## Done Today (今日完成)
- [x] 已完成的任务
```

**使用规则**:
1. ✅ 任何代理都可以拿起"Ready"任务
2. ✅ 开始时标记: `@代理名: 任务`
3. ✅ 完成时移到Done
4. ✅ 发现新任务时添加到队列
5. ✅ 每日清空Done Today

---

### 2️⃣ 主动Heartbeat工作流

**当前配置**: ✅ **已在HEARTBEAT.md中配置**

**工作流程**:
```
Heartbeat触发
    ↓
检查紧急事项 (30秒)
    ├─ 有人类消息? → 立即处理
    ├─ 有紧急阻塞? → 上报
    └─ 无紧急事项? → 进入工作模式
         ↓
工作模式 (使用剩余时间和token)
    ↓
1. 读取 tasks/QUEUE.md
2. 选择最高优先级的Ready任务
3. 执行有意义的工作
4. 更新队列状态
5. 如有剩余时间/token → 继续下一个任务
    ↓
结束前
    ├─ 记录工作到 memory/YYYY-MM-DD.md
    ├─ 更新任务队列
    └─ 如果重要，向团队汇报
```

---

### 3️⃣ Token预算策略

**优先级排序**:

| 优先级 | 类型 | 示例 | 处理方式 |
|--------|------|------|---------|
| P0 | 人类请求 | 用户发消息 | 立即处理 |
| P1 | 紧急任务 | 系统故障、deadline | 优先处理 |
| P2 | 高影响任务 | 核心功能开发 | 积极推进 |
| P3 | 维护任务 | 文档更新、优化 | 有空时做 |

**Token管理**:
```python
# 伪代码
if remaining_tokens < 5000:
    # 结束当前任务
    write_handoff_notes()
    update_queue_with_progress()
    sleep_until_reset()
else:
    # 继续工作
    pick_next_task()
```

---

## 🛠️ 完整设置步骤

### ✅ 步骤1: 创建任务队列 (已完成)

**位置**: `/home/node/.openclaw/workspace/tasks/QUEUE.md`

**状态**: ✅ 已创建并初始化

**当前任务**:
- Ready: 4个待办任务
- In Progress: 1个进行中
- Blocked: 0个
- Done Today: 3个已完成

---

### ✅ 步骤2: 配置Heartbeat (已完成)

**位置**: `/home/node/.openclaw/workspace/HEARTBEAT.md`

**状态**: ✅ 已配置主动工作模式

**关键配置**:
```markdown
## 2. Work Mode (use your time)

1. Read `tasks/QUEUE.md`
2. Pick highest-priority Ready task you can do
3. Do meaningful work on it
4. Update the queue
5. If time/tokens remain, pick another task
```

---

### 🔧 步骤3: 配置持续运行 (可选优化)

**当前Heartbeat频率**: 默认配置

**可选优化** - 增加频率以做更多工作:

```json5
// ~/.openclaw/openclaw.json
{
  "agents": {
    "defaults": {
      "heartbeat": {
        "every": "15m",  // 更频繁 = 更多工作
        "target": "last",
        "activeHours": { 
          "start": "06:00", 
          "end": "23:00" 
        }
      }
    }
  }
}
```

**注意**: 修改配置前必须备份！

---

### 🔔 步骤4: 设置Cron自动化 (高级)

**每日进度报告** (晚上10点):
```bash
cron add \
  --name "每日进度报告" \
  --schedule '{"kind":"cron","expr":"0 22 * * *","tz":"UTC"}' \
  --payload '{"kind":"agentTurn","message":"生成今日进度报告。读取tasks/QUEUE.md，总结：已完成任务、进行中任务、阻塞任务、明天计划。"}' \
  --session-target isolated \
  --delivery '{"mode":"announce"}'
```

**早晨启动** (早上7点):
```bash
cron add \
  --name "早晨启动" \
  --schedule '{"kind":"cron","expr":"0 7 * * *","tz":"UTC"}' \
  --payload '{"kind":"systemEvent","text":"早晨启动：审查任务队列，选择优先级最高任务，开始工作。"}' \
  --session-target main
```

**深夜工作** (凌晨3点，可选):
```bash
cron add \
  --name "深夜工作" \
  --schedule '{"kind":"cron","expr":"0 3 * * *","tz":"UTC"}' \
  --payload '{"kind":"agentTurn","message":"深夜工作时段。从队列拉取不需要人类输入的任务（研究、写作、分析）。记录进度。"}' \
  --session-target isolated \
  --delivery '{"mode":"announce"}'
```

---

## 📊 工作流示例

### 场景1: 早晨启动

```
6:00 AM - Heartbeat触发
    ↓
检查: 无紧急人类消息
    ↓
读取任务队列: "优化SimplerMem性能参数"
    ↓
执行工作:
  - 分析当前性能数据
  - 调整密度阈值
  - 运行测试验证
  - 记录优化结果
    ↓
更新队列:
  - 移动到Done Today
  - 添加发现的后续任务
    ↓
记录到 memory/2026-02-13.md
    ↓
向团队汇报: "SimplerMem性能优化完成，详见..."
```

---

### 场景2: 白天持续工作

```
每15-30分钟Heartbeat:
    ↓
1. 检查紧急事项
2. 如无紧急，从队列拿任务
3. 工作
4. 更新状态
5. 继续下一个任务
    ↓
人类消息到达:
    ↓
立即切换优先级
处理人类请求
完成后继续队列工作
```

---

### 场景3: 晚上收尾

```
11:00 PM - 最后一次Heartbeat
    ↓
检查当前任务状态
    ↓
如未完成:
  - 写详细交接笔记
  - 更新进度到队列
  - 标记为In Progress
    ↓
生成每日总结
    ↓
休眠到明早6:00 AM
```

---

## 🎯 实战指南

### 如何添加任务

**方法1: 直接编辑队列**
```bash
# 编辑任务队列
vim tasks/QUEUE.md

# 在 Ready 部分添加:
- [ ] 新任务描述
```

**方法2: 对话添加**
```
"请在任务队列添加：研究XXX技术"
```

**方法3: 代理自动添加**
代理在工作时发现新任务，会自动添加到队列

---

### 如何查看进度

**查看任务队列**:
```bash
cat tasks/QUEUE.md
```

**查看今日工作日志**:
```bash
cat memory/2026-02-13.md
```

**查看进度统计**:
```bash
# 统计各状态任务数
grep -c "## Ready" tasks/QUEUE.md
grep -c "## In Progress" tasks/QUEUE.md
grep -c "## Done Today" tasks/QUEUE.md
```

---

### 如何监控Token使用

**当前会话统计**:
```
/status
```

**查看历史使用**:
```bash
# 查看记忆文件大小趋势
ls -lh memory/*.md
```

---

## ⚠️ 反模式与最佳实践

### ❌ 不要做

1. **被动Heartbeat**
   ```markdown
   ❌ 错误: 检查 → HEARTBEAT_OK → 结束
   ```

2. **无任务队列**
   ```markdown
   ❌ 错误: 代理不知道该做什么
   ```

3. **独自运行**
   ```markdown
   ❌ 错误: 无协作，重复劳动
   ```

4. **忽略限额**
   ```markdown
   ❌ 错误: 任务中途被限流，丢失上下文
   ```

5. **无交接笔记**
   ```markdown
   ❌ 错误: 下次启动从头开始
   ```

---

### ✅ 最佳实践

1. **主动Heartbeat**
   ```markdown
   ✅ 正确: 检查 → 拿任务 → 工作 → 更新 → 继续
   ```

2. **维护任务队列**
   ```markdown
   ✅ 正确: 总有Ready任务可做
   ```

3. **团队协作**
   ```markdown
   ✅ 正确: 沟通、交接、避免重复
   ```

4. **预算管理**
   ```markdown
   ✅ 正确: 监控token，优雅降级
   ```

5. **详细笔记**
   ```markdown
   ✅ 正确: 下次启动无缝继续
   ```

---

## 📈 效果指标

在 `memory/metrics.md` 中追踪：

```markdown
# 自主工作指标

## 本周统计
- 完成任务数: 15
- Heartbeat生产率: 85%
- Token利用率: 78%
- 人类干预次数: 3

## 模式发现
- 最高产时段: 早晨6-9点
- 常见阻塞: 等待人类批准
- 自主任务类型: 研究、写作、代码审查
```

---

## 🔧 故障排查

### 问题1: 代理不工作

**症状**: Heartbeat总是返回 HEARTBEAT_OK

**原因**: 
- 任务队列为空
- HEARTBEAT.md未配置工作模式

**解决**:
```bash
# 检查队列
cat tasks/QUEUE.md

# 确保有Ready任务
vim tasks/QUEUE.md  # 添加任务

# 检查HEARTBEAT.md
cat HEARTBEAT.md  # 确保有Work Mode部分
```

---

### 问题2: 任务队列不更新

**症状**: Done Today不增长

**原因**:
- 代理没有写权限
- 任务过于模糊

**解决**:
```bash
# 检查权限
ls -l tasks/QUEUE.md

# 明确任务描述
❌ "改进系统"
✅ "优化SimplerMem密度阈值到0.4并测试"
```

---

### 问题3: Token很快用完

**症状**: 频繁达到限额

**原因**:
- Heartbeat过于频繁
- 任务过大

**解决**:
```markdown
# 调整Heartbeat频率
every: "30m"  # 从15m增加到30m

# 分解大任务
❌ "重构整个系统"
✅ "重构模块A的函数X"
✅ "重构模块B的函数Y"
```

---

## 🚀 进阶技巧

### 技巧1: 优先级标记

```markdown
## Ready
- [ ] P0: [紧急] 修复生产环境bug
- [ ] P1: [重要] 完成用户需求X
- [ ] P2: [常规] 更新文档
- [ ] P3: [低优] 代码清理
```

### 技巧2: 任务模板

```markdown
## Ready
- [ ] [研究] 主题: XXX | 输出: markdown报告 | 耗时: ~30min
- [ ] [编码] 功能: YYY | 测试: 必需 | 耗时: ~1h
- [ ] [审查] 文档: ZZZ | 输出: 改进建议 | 耗时: ~15min
```

### 技巧3: 周期性任务

```markdown
## Ready (每日)
- [ ] 生成每日进度报告
- [ ] 优化记忆文件 (SimplerMem)
- [ ] 审查任务队列优先级

## Ready (每周)
- [ ] 备份配置文件
- [ ] 清理旧日志
- [ ] 更新技能文档
```

---

## 📚 相关资源

### 相关技能

1. **memory-optimizer** (SimplerMem)
   - 自动优化记忆，节省token
   - 已集成到工作流

2. **superpowers**
   - 编程任务的完整工作流
   - TDD、调试、审查

3. **clawops**
   - 多技能编排
   - 复杂工作流管理

### 文档

- **官方README**: `skills/agent-autonomy-kit/README.md`
- **技能清单**: `SKILLS_GUIDE.md`
- **Heartbeat配置**: `HEARTBEAT.md`
- **任务队列**: `tasks/QUEUE.md` ✅

---

## 🎉 快速启动检查清单

完成以下检查，确保自主工作模式运行：

- [x] 任务队列已创建 (`tasks/QUEUE.md`)
- [x] Heartbeat已配置工作模式 (`HEARTBEAT.md`)
- [ ] 添加了至少3个Ready任务
- [ ] 测试运行一次Heartbeat，确认拿起任务
- [ ] 配置Cron自动化 (可选)
- [ ] 设置进度监控 (可选)

---

## 💡 核心要点

1. **任务队列是核心** - 总有工作可做
2. **Heartbeat是引擎** - 主动工作，不是被动检查
3. **Token是燃料** - 明智使用，优雅降级
4. **记录是记忆** - 详细笔记，无缝继续

---

**状态**: ✅ 系统已配置  
**任务队列**: ✅ 已创建  
**Heartbeat**: ✅ 已配置  
**当前Ready任务**: 4个

**开始使用**:
```bash
# 查看当前任务
cat tasks/QUEUE.md

# 添加新任务
vim tasks/QUEUE.md

# 等待下次Heartbeat自动工作
# 或手动触发测试
```

---

**文档版本**: v1.0.0  
**创建时间**: 2026-02-13  
**作者**: OpenClaw Team  
**基于**: agent-autonomy-kit by Team Reflectt

*闲置的代理是浪费的代理。持续工作。*
