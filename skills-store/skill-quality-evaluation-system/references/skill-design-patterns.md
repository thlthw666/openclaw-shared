# Claude Desktop Skill 设计模式

## 6 个核心模式

### 1. Description 是触发器

**原则**：Description 不只是说明书，是触发条件的精确定义。

**模板**：
```
[做什么] + [什么时候触发] + [关键词列表]
```

**示例对比**：
```markdown
❌ 差：Code review tool

✅ 好：Review code for bugs, security issues, and maintainability. 
Use when reviewing pull requests, checking code quality, analyzing diffs, 
or when user mentions "review", "PR", "code quality", or "best practices".
```

**关键要素**：
- 功能描述（Review code for...）
- 触发场景（when reviewing pull requests...）
- 关键词（"review", "PR", "code quality"...）

### 2. 用祈使句，不用对话语气

**原则**：Claude 遵循祈使指令的可靠性远高于问句。

**示例对比**：
```markdown
❌ 弱：能帮我 review 一下代码吗？

✅ 强：Review the current diff. Check for:
1. Security vulnerabilities
2. Performance issues
3. Code style violations
```

**技术原因**：
- 祈使句 = 明确指令
- 问句 = 模糊请求
- Claude 的训练数据中，祈使句的执行成功率更高

### 3. 指定输出格式

**原则**：没格式 → 每次输出不一致；有格式 → 可复用、可预测。

**示例**：
```markdown
## Output Format

返回格式：
```json
{
  "type": "feat|fix|docs|style|refactor|test|chore",
  "scope": "affected component",
  "description": "what changed",
  "body": "why changed (optional)"
}
```
```

**应用场景**：
- Commit message 生成
- API 响应格式化
- 报告生成
- 数据提取

### 4. 加入「先读」步骤

**原则**：不假设 Claude 了解项目，明确要求先读取上下文。

**模板**：
```markdown
## Instructions

1. 先读取相关文件：
   - 项目 README.md
   - 相关配置文件
   - 当前修改的文件

2. 然后执行任务...
```

**为什么重要**：
- Claude 的上下文窗口有限
- 不主动读取 = 基于假设工作
- 先读 = 基于事实工作

### 5. 明确 Out of Scope

**原则**：告诉 Claude 什么不做，比告诉它做什么更重要。

**示例**：
```markdown
## Out of Scope

不要：
- 修改核心业务逻辑
- 重构整个文件
- 添加新功能
- 修改测试用例

只做：
- 修复明显的 bug
- 改进代码可读性
- 添加必要的注释
```

**技术原因**：
- 防止 Claude 过度优化
- 控制变更范围
- 降低风险

### 6. 控制文件长度

**原则**：单个 Skill 文件 < 500 行。

**拆分策略**：
```
大 Skill（1000+ 行）
↓
拆分为：
- 核心 Skill（主流程）
- 子 Skill 1（特定场景）
- 子 Skill 2（特定场景）
- 共享配置文件
```

**为什么 500 行**：
- Claude 的注意力在长文本中会衰减
- 500 行是经验值（平衡完整性和可读性）

## 评分标准

### 静态分析维度

```python
static_checks = {
    "description_quality": {
        "长度": "≥100 字符",
        "触发场景": "包含'触发'、'使用场景'等关键词",
        "关键词": "至少 3 个触发关键词"
    },
    "instruction_clarity": {
        "祈使句": "使用'执行'、'创建'、'读取'等动词开头",
        "避免问句": "不使用'能否'、'可以吗'等问句"
    },
    "output_format": {
        "明确性": "包含'## Output Format'或'返回格式'节",
        "示例": "提供输出示例"
    },
    "scope_definition": {
        "Out of Scope": "包含'## Out of Scope'或'不支持'节",
        "边界清晰": "列出 2-3 个不做的事情"
    },
    "read_first_pattern": {
        "先读步骤": "包含'先读取'、'首先检查'等指令"
    },
    "length_control": {
        "文件长度": "<500 行"
    }
}
```

### 评分公式

```python
score = static_score * 0.4 + dynamic_score * 0.6
```

**权重说明**：
- 静态分析（40%）：代码质量、结构规范
- 动态评估（60%）：实际运行效果、测试通过率

## 参考资料

- 原文：https://mp.weixin.qq.com/s/xp0z764xqiPKdAxVESxngw
- 官方工具：anthropics/skill-eval-action