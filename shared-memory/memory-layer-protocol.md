# 分层记忆协议（Subject-Object Memory）

## 理念来源
借鉴 skillgraph-backend 的 Subject-Object Memory 设计：
- **Subject Memory**: 长期偏好、习惯、风格（关于"我"的记忆）
- **Object Memory**: 当前任务、临时上下文（关于"事"的记忆）

## 分层结构

### Layer 1: Subject Memory（主体记忆）
**位置**: `MEMORY.md`
**内容**: 
- 用户核心信息（名字、时区、位置）
- 身份信息（Agent 名字、模型）
- 系统配置基准（AppId、space_id、folder_token）
- P0 核心决策（飞书路由、cron 模型、Dinox 配置）
- 关键 ID 映射表

**特点**:
- 长期稳定，很少变化
- 跨任务复用
- 影响所有后续决策

### Layer 2: Object Memory（对象记忆）
**位置**: `memory/YYYY-MM-DD.md`
**内容**:
- 当天任务进展
- 临时上下文
- 阶段性结果
- 当前阻塞

**特点**:
- 短期有效（0-7天）
- 任务相关
- 按日归档

### Layer 3: Procedural Memory（程序记忆）
**位置**: `memory-system/Evolution-Rules.md` / `AGENTS.md`
**内容**:
- SOP（标准操作流程）
- 复用流程
- 纠错规则
- 系统约束

**特点**:
- 从经验中提炼
- 可复用的方法论
- 影响执行方式

### Layer 4: Index Memory（索引记忆）
**位置**: `memory-system/Index.md`
**内容**:
- 实体 ID（doc_token、table_id、event_id）
- URL 链接
- 文件路径
- message_id

**特点**:
- 快速查找
- 精确匹配
- 避免重复查询

## 写入规则

### 判断流程
```
新信息 → 判断类型 → 选择层级 → 写入对应文件
```

### 类型判断表
| 信息类型 | 写入层级 | 示例 |
|---------|---------|------|
| 用户偏好 | Subject (MEMORY.md) | "喜欢简洁的代码" |
| 长期决策 | Subject (MEMORY.md) | "不再使用 X 技术栈" |
| 系统配置 | Subject (MEMORY.md) | "Feishu AppId: xxx" |
| 当天任务 | Object (YYYY-MM-DD.md) | "今天完成了技能清理" |
| 临时结果 | Object (YYYY-MM-DD.md) | "生成了清理方案文档" |
| 成功 SOP | Procedural (Evolution-Rules.md) | "批量文件操作必须分批" |
| 实体 ID | Index (Index.md) | "看板 table_id: tblDkZqRGTNXSl82" |

### 写入约束
1. **MEMORY.md 只写持久信息**：稳定偏好、长期决策、系统配置
2. **单次任务写到日志**：`memory/YYYY-MM-DD.md`
3. **写入前先查重**：用 `memory_search` 检查是否已存在
4. **总长度控制**：MEMORY.md 保持在 6,000 字符以内

## 读取规则

### 启动时读取顺序
1. `MEMORY.md` - 获取 Subject Memory
2. `memory/startup-context.md` - 获取热层核心状态
3. `memory/YYYY-MM-DD.md` (今天+昨天) - 获取 Object Memory
4. 按需读取 `memory-system/` - 获取 Procedural Memory

### 任务执行时
- 优先使用 Subject Memory（长期偏好）
- 结合 Object Memory（当前上下文）
- 遵守 Procedural Memory（执行规则）
- 查询 Index Memory（快速定位）

## 维护规则

### 每日维护（Heartbeat）
- 检查 MEMORY.md 长度，超过 6,000 字符时整理
- 将过时条目移除
- 将重要决策从日志升级到 MEMORY.md

### 每周维护（Dream）
- 去重：合并相似条目
- 压缩：精简冗余描述
- 升级：一次性经验 → 稳定规则
- 归档：过期信息移到历史

## 升级门槛

只有满足以下条件的信息才能从 Object Memory 升级到 Subject Memory：
1. **重复验证**：至少在 2 个不同任务中被使用
2. **跨任务复用**：影响多个后续任务
3. **稳定价值**：不会因时间推移而失效

## 示例

### ❌ 错误：所有信息都写 MEMORY.md
```markdown
## 2026-05-01
- 今天清理了技能
- 生成了清理方案
- 发送了飞书文档
- 用户确认执行
```

### ✅ 正确：分层写入
**MEMORY.md (Subject)**:
```markdown
## P0 核心决策
### 技能管理
- 技能变动必须同步更新技能图谱
- 批量文件操作必须分批+限流
```

**memory/2026-05-01.md (Object)**:
```markdown
## 技能清理任务
- 从 511 个技能减少到 298 个（42%）
- 清理了 193 个备份/缓存文件
- 生成清理方案：https://www.feishu.cn/docx/F3cKdsiqJohz44x2aOQcSFfxnJc
```

**memory-system/Evolution-Rules.md (Procedural)**:
```markdown
## R-2026-05-01-10: 批量文件操作必须分批+限流
- 每批≤20个文件
- 批次间隔≥2秒
- 每批后检查context使用率，超70%停止
```

**memory-system/Index.md (Index)**:
```markdown
## 飞书文档
- 技能清理方案: F3cKdsiqJohz44x2aOQcSFfxnJc
```

## 与现有系统的兼容性

### 保持现有结构
- `MEMORY.md` 继续作为 Subject Memory
- `memory/YYYY-MM-DD.md` 继续作为 Object Memory
- `memory-system/` 继续作为 Procedural Memory

### 新增功能
- 明确分层规则
- 严格写入约束
- 升级门槛
- 维护节奏

## 实施步骤

1. ✅ 创建本协议文档
2. ⏳ 更新 AGENTS.md，引用本协议
3. ⏳ 创建 memory-system/Index.md
4. ⏳ 整理现有 MEMORY.md，移除临时信息
5. ⏳ 在 Heartbeat 中添加分层检查

---

**版本**: v1.0
**创建时间**: 2026-05-01
**适用范围**: 所有六代理
