---
description: '自动读取公文链接，分析结构特征，提取可复用模板，更新 official-document-writing 技能。用户只需发送"公文链接
  + 进化/素材"即可触发完整闭环。


  触发场景：用户需要管理、创建、搜索技能时


  关键词：official、document、skill、evolution'
metadata: {}
name: official-document-skill-evolution
---



# Official Document Skill Evolution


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


## 触发条件

用户消息同时满足：
1. 包含 URL（http:// 或 https://）
2. 包含触发词：`进化` / `素材` / `技能进化` / `进化素材` / `吸收` / `沉淀`
3. 上下文提到"公文" / "理论文章" / "评论" / "讲话" / "发言"

## 完整闭环流程

```
用户输入
  ↓
识别链接类型
  ↓
抓取正文（wechat-reader / web_fetch）
  ↓
分析文章结构
  ↓
判断公文子型
  ↓
提取结构模板
  ↓
更新技能库
  ↓
返回进化报告
```

## 执行步骤

### 1. 抓取正文

**微信公众号**：
```bash
python3 ~/.hermes/skills/wechat-reader/scripts/fetch_wechat_article.py "<URL>" /tmp/article.md
```

**其他网页**：
```python
from hermes_tools import terminal
result = terminal(f'curl -s "{url}" | pandoc -f html -t markdown')
```

保存到：`/tmp/official_article_<timestamp>.md`

### 2. 分析文章结构

调用 LLM 分析，使用以下提示词：

```markdown
# 公文结构分析任务

请分析以下文章的结构特征，判断其属于哪种公文子型。

## 文章内容
{article_content}

## 已知公文子型（参考）
1. 法定工作报告：法定开场 → 履职回顾 → 不足说明 → 下一年任务
2. 理论署名文章：历史 → 理论 → 现实 → 方法
3. 短理论评论：概念界定 → 关系判断 → 正反展开 → 实践收束
4. 岗位摆入型学习教育短评：岗位切口 → 总判断 → 状态校准 → 行动收束
5. 辩证关系型理论文章：维度分解 → 对立统一 → 偏差辨析 → 制度落地
6. 行动闭环型理论文章：认识 → 态度 → 能力/方法 → 结果/考核
7. 实干落实型理论文章：政治定性 → 战场落点 → 方法支撑 → 民生检验
8. 维度解读型理论文章：理论 → 历史 → 实践
9. 总要求拆解型理论文章：必要性展开 → 亮出总要求 → 逐条拆解落实
10. 误区纠偏型理论文章：点明误区 → 剖析根源 → 说明危害 → 给出正解
11. 症候剖析型理论文章：隐喻定题 → 症候展开 → 危害上收 → 破局收束
12. 案例警示型理论文章：通报切口 → 问题定性 → 根源辨析 → 整改要求
13. 核心三问型理论文章：为谁而树 → 树什么样 → 靠什么树
14. 年度工作要点：总体要求 → 板块分组 → 任务条目 → 责任闭环
15. 学习辅导型理论讲稿：开场贴题 → 亮框架 → 系统阐释 → 方法要求
16. 领导考察座谈会通稿：标题总括 → 考察行程 → 现场互动 → 座谈部署
17. 人大常委会闭幕会讲话：会议定性 → 成果确认 → 规划意义 → 任务部署

## 输出要求（JSON 格式）

{
  "article_title": "文章标题",
  "article_url": "原始链接",
  "subtype_match": "最匹配的子型名称",
  "confidence": 0.85,
  "structure_analysis": {
    "段落数": 5,
    "结构层次": ["开场定调", "理论阐释", "实践要求", "方法保障", "政治收束"],
    "关键转折词": ["首先", "其次", "再次", "最后"],
    "论证方式": "递进式"
  },
  "template_extraction": {
    "开场模式": "引用领导讲话 + 政治定性",
    "主体结构": "三段论：为什么 → 是什么 → 怎么办",
    "收束模式": "政治站位 + 行动号召"
  },
  "reusable_patterns": [
    "开场引用权威论述的标准格式",
    "三个维度展开的并列结构",
    "收束时的政治高度提升手法"
  ],
  "is_new_subtype": false,
  "suggested_template_name": "template-political-positioning-theory-article.md"
}
```

### 3. 判断是否需要新增子型

**判断逻辑**：
- `confidence < 0.7`：可能是新子型
- `is_new_subtype = true`：确认新子型
- 已有子型但结构有显著差异：考虑创建变体模板

### 4. 提取结构模板

生成标准化模板文件：

```markdown
---
description: {subtype_match} 结构模板
source: {article_url}
extracted_date: {timestamp}
---

# {subtype_match}

## 适用场景
{从文章推断的适用场景}

## 标准结构

### 第一部分：{结构层次[0]}
- 功能：{功能说明}
- 典型开场：{提取的开场模式}
- 字数占比：{估算}

### 第二部分：{结构层次[1]}
- 功能：{功能说明}
- 展开方式：{提取的展开方式}
- 字数占比：{估算}

...

## 关键要素
- 必备元素：{列举}
- 可选元素：{列举}
- 禁忌元素：{列举}

## 语言特征
- 政治高度：{高/中/低}
- 理论密度：{高/中/低}
- 案例使用：{多/适中/少}

## 示例片段
{从原文提取的典型段落}

## 注意事项
{从分析中总结的写作要点}
```

### 5. 更新技能库

**如果是已有子型**：
- 更新对应的 `template-*.md` 文件
- 在 `SKILL.md` 中添加新的示例引用

**如果是新子型**：
- 创建新的 `template-{name}.md` 文件
- 更新 `SKILL.md` 的子型列表
- 更新 `references/document-types.md`
- 更新 `references/structure-templates.md`

**更新位置**：
```
~/.openclaw/workspace-writer-agent/skills/writing-superpowers/skills/official-document-writing/
├── SKILL.md（更新子型列表）
└── references/
    ├── template-{new}.md（新增）
    ├── document-types.md（更新）
    └── structure-templates.md（更新）
```

### 6. 生成进化报告

返回给用户：

```markdown
# 公文技能进化报告

## 📄 源文章
- 标题：{article_title}
- 链接：{article_url}
- 抓取时间：{timestamp}

## 🎯 子型判断
- 匹配子型：**{subtype_match}**
- 置信度：{confidence}
- 是否新子型：{is_new_subtype}

## 📊 结构分析
{structure_analysis 的可视化展示}

## 📝 提取的模板
- 模板名称：{suggested_template_name}
- 保存位置：`references/{suggested_template_name}`

## 🔄 技能更新
- ✅ 已更新 `official-document-writing/SKILL.md`
- ✅ 已创建/更新模板文件
- ✅ 已同步到技能索引

## 💡 可复用模式
{列举 reusable_patterns}

## 📦 验证
- 技能打包测试：{通过/失败}
- 模板语法检查：{通过/失败}

---
**进化完成**！下次写作时可直接使用此模板。
```

## 使用示例

### 示例 1：用户发送微信公众号链接
```
用户: https://mp.weixin.qq.com/s/FonsYNOW5qP3RrLq5k_c6g 作为公文写作技能进化素材

代理执行:
1. 识别为微信公众号链接
2. 调用 wechat-reader 抓取正文
3. 分析结构：辩证关系型理论文章
4. 提取模板：立足一域 ↔ 胸怀全局
5. 更新 template-dialectical-relationship-article.md
6. 返回进化报告
```

### 示例 2：用户发送人民网链接
```
用户: https://www.peopleapp.com/column/xxx 进化素材

代理执行:
1. 识别为普通网页
2. 调用 web_fetch 抓取
3. 分析结构：岗位摆入型学习教育短评
4. 已有模板，补充新案例
5. 更新 template-self-placement-commentary.md
6. 返回进化报告
```

## 错误处理

### 抓取失败
- 微信文章：尝试备用抓取方法
- 普通网页：提示用户提供 PDF 或纯文本

### 分析失败
- 置信度过低：请求用户确认子型
- 结构不清晰：标记为"待人工审核"

### 更新失败
- 文件权限问题：提示用户检查目录权限
- 语法错误：回滚更新，保留原文件

## 配置

### 工作目录
```bash
~/.hermes-profiles/writing/skill-evolution/
├── articles/           # 抓取的原文
├── analysis/          # 结构分析结果
├── templates/         # 提取的模板草稿
└── reports/           # 进化报告
```

### 环境变量
```bash
SKILL_EVOLUTION_AUTO_COMMIT=true   # 自动提交更新
SKILL_EVOLUTION_BACKUP=true        # 更新前备份
SKILL_EVOLUTION_NOTIFY=feishu      # 完成后通知渠道
```

## 高级功能

### 批量进化
```
用户: 把这 5 篇文章都作为进化素材
[URL1]
[URL2]
[URL3]
[URL4]
[URL5]

代理: 自动串行处理，生成汇总报告
```

### 对比分析
```
用户: 对比这两篇文章的结构差异
[URL1] vs [URL2]

代理: 生成结构对比图，建议合并或分化子型
```

### 模板验证
```
用户: 用新模板写一篇测试文章

代理: 
1. 选择最新进化的模板
2. 生成测试文章
3. 验证模板可用性
4. 返回验证报告
```

## 注意事项

1. **版权合规**：仅用于学习和技能进化，不公开传播原文
2. **质量把关**：低质量文章不应进化到技能库
3. **定期清理**：每月清理过时或低频使用的模板
4. **版本管理**：重要更新前创建 Git 提交

## 与其他技能的协同

- `wechat-reader`：提供微信文章抓取能力
- `official-document-writing`：被进化的目标技能
- `writing-with-ljg-core`：提供结构分析能力
- `skill-manage`：提供技能文件管理能力


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.