# Skill Search 机制

## 来源
**文章**: MoliBot Agent 的 Skill Search 工具改造  
**链接**: https://mp.weixin.qq.com/s/mA03w3P48-voOeYu0hnOOQ  
**源码**: https://github.com/gusibi/molibot/blob/master/src/lib/server/agent/tools/skillSearch.ts  
**提取时间**: 2026-05-01

---

## 核心理念

> **把 Skill 从"提示词中的隐式能力"变成"运行时中的显式能力"**

Agent 在面对非纯文本任务时，不是默认自己动手，而是**先查有没有现成 Skill**。

---

## MoliBot 源码核心机制

### 两层搜索策略
```typescript
// 第一层：本地搜索（快速、便宜）
matches = searchSkillsLocally(skills, intent, maxResults)

// 第二层：AI 意图识别（语义理解）
if (!isClearLocalWinner(matches)) {
    apiResult = await searchSkillsViaApi(...)
}

// 判断是否是明确的本地赢家
function isClearLocalWinner(matches): boolean {
    if (matches.length === 0) return false
    if (matches.length === 1) return matches[0].score >= 40
    return matches[0].score >= 40 && matches[0].score - matches[1].score >= 15
}
```

### 输出结构
```typescript
interface SkillSearchMatch {
    skill: LoadedSkill
    score: number        // 0-100
    reasons: string[]    // 可解释性
}
```

### API 调用
```typescript
// 构建提示词
function buildApiPrompt(intent: string, skills: LoadedSkill[]): string {
    return `User intent: ${intent}
Available skills:
${skills.map(s => `- name=${s.name}; description=${s.description}`).join('\n')}
Return JSON: {matched, skillName, confidence, reason}`
}
```

---

## 本系统实现

### 落地产出
**脚本**: `/root/.openclaw/scripts/skill_search.py`

### 核心功能
1. **Local Search**：中英文分词 + 关键词匹配
2. **去重机制**：按 (scope, name) 去重
3. **评分机制**：
   - 精确匹配：100分
   - 技能名包含意图：80分
   - 意图包含技能名：60分
   - description 关键词：最多40分

### 使用方式
```bash
# 基本搜索
python3 scripts/skill_search.py "创建飞书任务" --max-results 5

# 只用本地搜索
python3 scripts/skill_search.py "搜索天气" --mode local

# 输出 JSON
python3 scripts/skill_search.py "处理微信文章" --json
```

### 示例输出
```
1. feishu-task
   skill_file: /root/.openclaw/extensions/openclaw-lark/skills/feishu-task
   scope: extension
   score: 40
   reasons: description_keyword_match(7)
2. feishu-create-doc
   skill_file: /root/.openclaw/extensions/openclaw-lark/skills/feishu-create-doc
   scope: extension
   score: 40
   reasons: description_keyword_match(5)
```

---

## 与本系统的关系

### 已有的机制
- ✅ `skill-router.json` - 静态路由表
- ✅ `Capability Index` - 六代理能力索引
- ✅ `skill_search.py` - 本地搜索工具

### 差距
- ❌ 没有 API 语义搜索层
- ❌ Agent 不主动调用 skill_search

### 关键差异（MoliBot vs 本系统）

| 机制 | MoliBot | 本系统 | 说明 |
|------|---------|--------|------|
| 本地搜索 | 简单字符串匹配 | 中英文分词 | 本系统支持中文 |
| API 搜索 | OpenAI 调用 | 未实现 | 缺少 API 层 |
| 评分 | 0-100 | 0-100 | 一致 |
| 去重 | 无 | (scope, name) | 本系统更干净 |
| 输出 | score + reasons | score + reasons | 一致 |

---

## 可落地的改进

### 短期
1. ✅ 修复中文分词问题（已完成）
2. ✅ 实现去重机制（已完成）

### 中期
1. ⏳ 实现 API 语义搜索（需要 API Key）
2. ⏳ 在 AGENTS.md 加入 `<skill-policy>` 块

### 长期
1. 🔍 Agent 主动调用 skill_search（需要修改 Agent 行为）

---

## 关键引用

> If the task is not a direct text-only answer, first check whether an installed skill can handle it. Use skill_search before falling back to generic tools or custom code. Explicit slash skill invocation still has highest priority.

---

## 标签
- skill-search
- 显式调用
- 运行时能力
- 两层搜索
- Claude Code 启发
- MoliBot
