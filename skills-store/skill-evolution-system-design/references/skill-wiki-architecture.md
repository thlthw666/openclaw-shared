# 技能 Wiki 架构设计

## 目录结构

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
├── evolution.json              # 进化记录
└── scripts/
    └── evolve.py               # 技能进化脚本
```

## 设计原则

### 1. 分离关注点

- **SKILL.md**：保持简洁（< 500 行），只包含核心使用指南
- **wiki/raw/**：保存原始资料，带时间戳和来源标记
- **wiki/compiled/**：保存 LLM 编译后的结构化知识
- **wiki/index.md**：知识图谱索引，建立词条之间的关联

### 2. 可追溯性

- 每个原始资料都有时间戳和来源
- 每个编译后的词条都链接回原始资料
- evolution.json 记录每次进化的历史

### 3. 渐进式增长

- 从零开始，逐步积累
- 每次投喂都是增量更新
- 不破坏现有结构

### 4. 自动化优先

- LLM 自动编译知识
- 自动缝合到 SKILL.md
- 自动健康检查

## 知识分类

### Concepts（概念）

定义、用途、关联。例如：
- "LLM Wiki"：使用 LLM 驱动的知识库系统
- "反向链接"：词条之间的双向关联

### Patterns（设计模式）

成功案例、适用场景。例如：
- "Obsidian + LLM 工作流"：使用 Obsidian 管理知识，LLM 编译
- "投喂-编译-缝合循环"：持续进化的工作流

### Anti-Patterns（反模式）

失败案例、避坑指南。例如：
- "手动维护知识库"：容易过时和腐化
- "一次性投喂"：缺乏持续积累

### Best Practices（最佳实践）

经验总结、推荐做法。例如：
- "定期健康检查"：每周自动检查知识库质量
- "保持 SKILL.md 简洁"：详细内容留在 wiki/

## 与现有系统的关系

### skill-evolution-manager

- **职责**：管理"使用中的经验"（Trajectory 日志、用户反馈）
- **数据源**：实际使用记录
- **输出**：evolution.json

### skill-wiki-evolver（新）

- **职责**：管理"投喂的知识"（文章、案例、教程）
- **数据源**：外部资料
- **输出**：wiki/ 目录

### 协同工作

- 使用经验 → evolution.json → 缝合到 SKILL.md
- 投喂知识 → wiki/ → 编译后缝合到 SKILL.md
- 两者互补，共同推动技能进化