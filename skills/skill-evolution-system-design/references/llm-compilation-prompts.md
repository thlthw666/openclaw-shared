# LLM 编译 Prompt 模板

## 编译 Prompt

用于从原始资料中提炼结构化知识。

```
你是一个技能知识库编译器。

任务：从以下原始资料中提炼结构化知识。

原始资料：
{raw_content}

当前技能：{skill_name}
当前 SKILL.md 摘要：{skill_summary}

请提炼：
1. 核心概念（Concepts）：定义、用途、关联
2. 设计模式（Patterns）：成功案例、适用场景
3. 反模式（Anti-Patterns）：失败案例、避坑指南
4. 最佳实践（Best Practices）：经验总结、推荐做法

输出格式：JSON
{
  "concepts": [
    {
      "name": "概念名称",
      "definition": "定义",
      "usage": "用途",
      "related": ["相关概念1", "相关概念2"]
    }
  ],
  "patterns": [
    {
      "name": "模式名称",
      "description": "描述",
      "use_cases": ["适用场景1", "适用场景2"],
      "example": "示例"
    }
  ],
  "anti_patterns": [
    {
      "name": "反模式名称",
      "description": "描述",
      "problems": ["问题1", "问题2"],
      "solution": "解决方案"
    }
  ],
  "best_practices": [
    {
      "name": "最佳实践名称",
      "description": "描述",
      "rationale": "原因",
      "example": "示例"
    }
  ]
}
```

## 缝合 Prompt

用于将编译后的知识缝合到 SKILL.md。

```
你是一个技能文档编辑器。

任务：把以下知识精华缝合到 SKILL.md 中。

当前 SKILL.md：
{current_skill_md}

待缝合知识：
{compiled_knowledge}

要求：
1. 保持 SKILL.md 简洁（< 500 行）
2. 按优先级插入对应章节
3. 详细内容用链接指向 wiki/compiled/
4. 不破坏现有结构
5. 如果某个章节不存在，创建新章节
6. 如果某个知识点已存在，更新而不是重复

输出：更新后的 SKILL.md 完整内容
```

## 健康检查 Prompt

用于定期检查知识库质量。

```
你是一个知识库质量检查器。

任务：检查以下技能知识库的健康度。

技能名称：{skill_name}
SKILL.md：{skill_md}
wiki/index.md：{wiki_index}

请检查：
1. 矛盾信息：找出相互矛盾的内容
2. 缺失内容：识别应该补充的主题
3. 过时内容：标记可能过时的信息
4. 新关联：发现词条之间的新关联
5. 深入主题：建议值得深入研究的主题

输出格式：JSON
{
  "contradictions": [
    {
      "location1": "位置1",
      "location2": "位置2",
      "description": "矛盾描述"
    }
  ],
  "missing_topics": [
    {
      "topic": "主题名称",
      "rationale": "为什么需要"
    }
  ],
  "outdated_content": [
    {
      "location": "位置",
      "reason": "过时原因"
    }
  ],
  "new_connections": [
    {
      "concept1": "概念1",
      "concept2": "概念2",
      "relationship": "关系描述"
    }
  ],
  "deep_dive_suggestions": [
    {
      "topic": "主题名称",
      "rationale": "为什么值得深入"
    }
  ]
}
```

## Prompt 设计原则

1. **明确任务**：清楚说明 LLM 的角色和任务
2. **结构化输出**：要求 JSON 格式，便于程序处理
3. **上下文感知**：提供当前技能的上下文信息
4. **质量控制**：明确输出要求和约束
5. **可扩展性**：设计时考虑未来可能的扩展