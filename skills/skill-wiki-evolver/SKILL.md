---
description: 技能进化引擎。把每个 Skill 当成 Wiki，通过投喂知识（文章/案例/教训）让技能文档自动进化、积累经验、实现复利效应。支持"入某技能知识库"自然语言调用。适用于"把这篇文章加入
  tdx 技能知识库""投喂这个案例到 wechat-reader""让 feishu-bitable 技能学习这个最佳实践"等请求。
metadata: {}
name: skill-wiki-evolver
---



# skill-wiki-evolver


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 🎯 核心理念

借鉴 Karpathy 的个人知识库方案：
```
投喂知识 → LLM编译Wiki → 缝合到SKILL.md → 使用验证 → 持续进化 → 复利增长
```

每个 Skill 不再只是"使用说明书"，而是"活的知识库"。

---

## 📁 技能 Wiki 结构

```
skill-name/
├── SKILL.md                    # 核心使用指南（保持简洁）
├── wiki/                       # 技能知识库
│   ├── raw/                    # 原始投喂资料
│   │   ├── article-001.md      # 相关文章
│   │   ├── case-002.md         # 实战案例
│   │   └── error-003.md        # 失败教训
│   ├── compiled/               # LLM 编译后的结构化知识
│   │   ├── concepts/           # 概念词条
│   │   ├── patterns/           # 设计模式
│   │   ├── anti-patterns/      # 反模式
│   │   └── best-practices/     # 最佳实践
│   └── index.md                # 知识图谱索引
├── evolution.json              # 进化记录（现有）
└── scripts/
    └── evolve.py               # 技能进化脚本
```

---

## 🚀 使用方式

### 自然语言调用（推荐）

```
"把这篇文章加入 tdx 技能知识库"
"投喂这个案例到 wechat-reader"
"让 feishu-bitable 技能学习这个最佳实践"
"入 tdx 知识库：今天遇到的坑是..."
```

Agent 会自动：
1. 识别目标技能（tdx / wechat-reader / feishu-bitable）
2. 提取知识内容（文章 URL / 文本 / 文件）
3. 调用进化流程（feed → compile → stitch）

### 命令行调用

```bash
# 投喂文章
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --feed "https://example.com/article"

# 投喂文本
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --feed-text "今天遇到的坑：..."

# 投喂文件
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --feed-file "case-study.md"

# 编译知识
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --compile

# 缝合到 SKILL.md
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --stitch

# 健康检查
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --health-check

# 一键进化（feed + compile + stitch）
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill tdx-main-formula-generator \
  --feed "https://example.com/article" \
  --auto
```

---

## 🔄 五步进化流程

### Step 1: 投喂知识（Feed）

保存原始资料到 `wiki/raw/`，带时间戳和来源标记。

**支持的输入**：
- URL（自动下载文章内容）
- 纯文本（直接保存）
- 本地文件（复制到 wiki/raw/）

### Step 2: LLM 编译（Compile）

LLM 自动提炼：
- **核心概念**：定义、用途、关联 → `wiki/compiled/concepts/`
- **设计模式**：成功案例、适用场景 → `wiki/compiled/patterns/`
- **反模式**：失败案例、避坑指南 → `wiki/compiled/anti-patterns/`
- **最佳实践**：经验总结、推荐做法 → `wiki/compiled/best-practices/`

同时建立反向链接，更新 `wiki/index.md`。

### Step 3: 缝合到 SKILL.md（Stitch）

把 `wiki/compiled/` 中的精华内容，按优先级缝合到 SKILL.md 对应章节：
- 保持 SKILL.md 简洁（< 500 行）
- 详细内容用链接指向 `wiki/compiled/`
- 不破坏现有结构

### Step 4: 使用验证（Validate）

实际使用中自动记录：
- 成功案例 → 强化对应模式
- 失败案例 → 标记反模式
- 用户反馈 → 记录到 `evolution.json`

### Step 5: 自动维护（Maintain）

每周健康检查：
- 找出 Wiki 中的矛盾信息
- 补充缺失的内容（可联网搜索）
- 发现词条之间的新关联
- 建议值得深入的新主题
- 清理过时内容

---

## 📊 复利效应

### 知识积累复利
- 每次投喂 → Wiki 增长
- 每次使用 → 验证强化
- 每周维护 → 自动优化

### 跨技能复利
- 相似模式自动关联
- 反模式跨技能共享
- 最佳实践全局复用

### 时间复利
- 第 1 周：10 篇资料 → 基础 Wiki
- 第 4 周：40 篇资料 → 结构化知识网络
- 第 12 周：120 篇资料 → 领域专家级技能

---

## 🎯 六代理共享

### 共享机制

所有技能的 Wiki 存储在各自的 `wiki/` 目录下，六代理共享访问：
- general-agent
- trend-agent
- stock-analyst-agent
- writer-agent
- cognitive-agent
- tech-explorer-agent

### 共享规则

1. **读取权限**：所有代理都可以读取任何技能的 Wiki
2. **写入权限**：任何代理都可以向任何技能投喂知识
3. **编译权限**：任何代理都可以触发编译和缝合
4. **冲突解决**：后写入者覆盖，保留 Timeline 记录

### 同步机制

- 投喂知识时，自动记录到 `/root/.openclaw/shared-memory/skill-wiki-sync.log`
- 每次编译后，自动更新 `/root/.openclaw/shared-memory/capability-index.json`
- 每周健康检查时，自动同步到 `/root/.openclaw/shared-memory/skill-wiki-health.json`

---

## 🛡️ 避坑指南

### 坑一：一开始就想搞大而全
- ❌ 错误：给所有技能都建 Wiki
- ✅ 正确：从 1-2 个高频技能开始（如 tdx-main-formula-generator、wechat-reader）

### 坑二：依赖云服务，不存本地
- ❌ 错误：把知识放 Notion/飞书
- ✅ 正确：全部存本地 markdown，LLM 直接读取

### 坑三：前期不够"教"LLM
- ❌ 错误：一开始就全自动
- ✅ 正确：前期手动调几次，告诉 LLM 你喜欢的风格

---

## 📈 评估指标

### 技能进化健康度
- **知识积累量**：wiki/raw/ 文件数
- **编译质量**：wiki/compiled/ 词条数
- **使用频率**：Trajectory 日志中的调用次数
- **成功率**：成功案例 / 总调用次数
- **复利效应**：知识积累速度（每周新增词条数）

### 达尔文评分集成
在现有的四维评分基础上，新增"技能 Wiki 健康度"维度：
- **Skill 进化（30%）**：evolution.json 沉淀
- **Brain 进化（25%）**：实体增长 + lint 健康度
- **Trajectory 复盘（15%）**：Hermes 日志质量
- **棘轮纪律（15%）**：snapshot/revert 机制
- **Skill Wiki 健康度（15%）**：知识积累 + 编译质量 + 使用验证

---

## 🔗 与现有系统集成

### 与 skill-evolution-manager 的关系
- **skill-evolution-manager**：管理"使用中的经验"（Trajectory 日志、用户反馈）
- **skill-wiki-evolver**：管理"投喂的知识"（文章、案例、教程）
- **协同工作**：
  - 使用经验 → evolution.json → 缝合到 SKILL.md
  - 投喂知识 → wiki/ → 编译后缝合到 SKILL.md

### 与 Brain 的关系
- **Brain**：跨 Agent 共享的全局知识库
- **Skill Wiki**：单个技能的专属知识库
- **数据流向**：
  - Skill Wiki 中验证的模式 → 升级到 Brain
  - Brain 中的通用知识 → 下发到相关 Skill Wiki

---

## 📚 延伸阅读

- [编译 Prompt 模板](references/compile-prompt.md)
- [缝合 Prompt 模板](references/stitch-prompt.md)
- [健康检查规则](references/health-check-rules.md)
- [六代理共享协议](references/six-agents-sharing-protocol.md)


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。



---

## 延伸阅读：Wiki 知识库

本技能配备了持续进化的知识库，详见 [wiki/index.md](wiki/index.md)。

**核心内容**：
- [Concepts](wiki/compiled/concepts/): 1 条
- [Patterns](wiki/compiled/patterns/): 1 条
- [Anti-Patterns](wiki/compiled/anti-patterns/): 1 条
- [Best-Practices](wiki/compiled/best-practices/): 1 条

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.