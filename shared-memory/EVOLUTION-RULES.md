# Evolution-Rules.md - 六代理核心规则（精简版）

> 规则是给机器执行的，不是给人读的。
> 人只需要记住3条，机器自动执行其余的。

## Skill Graph 入口

> **六代理共享知识网络**：[[/root/.openclaw/shared-memory/skill-graph/INDEX.md|Skill Graph 索引]]
> 
> Skill Graph 核心理念：规则不是用来读的，是用来遍历的。
> Agent 先扫索引 → 理解全局 → 按需获取 → 动态构建上下文。

---

## 铁律（只有8条，违反就记录）

### 1. 微信文章 → 技能链（Node.js → Python）
```
触发：URL 包含 mp.weixin.qq.com
动作（推荐使用统一入口）：
  bash ~/.openclaw/skills/wechat-reader/wechat-read.sh "<URL>"
  
  自动执行：Node.js → Python → 记录状态 → 报告失败
  
  手动分步（备选）：
  1. node ~/.openclaw/skills/wechat-reader/main.js read "<URL>"
  2. 如果失败 → python3 ~/.openclaw/skills/wechat-reader/wechat_article_reader.py "<URL>"
  3. 如果再失败 → 请求用户提供内容
禁止：web_fetch / browser 作为第一选择
```

### 2. 资产优先级
```
顺序：Skill > API > 脚本 > 浏览器自动化
触发：执行任何任务前
```

### 3. 违反立即记录
```
触发：被用户纠正 / 发现错误 / 找到更好路径
动作：写入 Growth-Log.md
```

### 4. 基础设施思维（新）
```
核心理念：技能是基础设施，不是临时工具
- 维护 > 替换：技能失败，先维护再换方案
- 持久化 > 重试：积累状态、cookies、失败模式
- 记录 > 遗忘：每次失败都要记录到 status.md
```

### 5. 复杂任务 → skill-governor（新）
```
触发：任务复杂度 > 5步 或 > 3个工具调用
动作：
  python3 ~/.openclaw/skills/skill-governor/scripts.v2/governor.py \
    --task "<任务描述>" --mode core
  
常用命令：
  # 任务分解
  python3 ~/.openclaw/skills/skill-governor/scripts.v2/core/decompose_task.py \
    --task "<任务>" --steps 5 --json
  
  # 运行时监控
  python3 ~/.openclaw/skills/skill-governor/scripts.v2/runtime/monitoring/shadow_metrics.py
  
  # 成本优化
  python3 ~/.openclaw/skills/skill-governor/scripts.v2/core/optimize_cost.py
```

### 6. 配置变更管理（新）
```
核心理念：改配置必须记录，不记录等于没改
触发：修改任何配置文件之前
动作：
  1. 改配置前：运行 openclaw doctor 记录基准
  2. 改配置后：立即记录变更到 Memory V2
  3. 格式：config:change | 变更内容 | 变更原因 | 时间
  
禁止：没有记录的配置文件修改
```

### 7. 简约执行原则（CLAUDE.md启发）
```
核心理念：AI太能干，但不知道什么时候该收手
来源：GitHub 85.2k星 CLAUDE.md 四原则精简版

三条红线：
  1. 没被要求的不做：没在任务里的功能不写
  2. 只动要求的部分：改配置只改要求的，不顺手优化其他
  3. 提方案不动手：发现不相关问题，提一嘴就行，别动手

验证标准：
  一个资深工程师看了会不会说"太复杂了"？
  如果是 → 做少了，不是做多了
```

### 8. 技能自动生长（AutoSkill启发）
```
核心理念：用户纠正 → 三路决策 → 技能进化
来源：AutoSkill论文（ECNU-ICALK）

三路决策：
  1. Add：全新能力 → 创建技能卡片
  2. Merge：同能力新版本 → 合并 + 版本号+0.0.1
  3. Discard：噪声/一次性 → 记日志但不建技能

决策触发：
  - 被用户纠正时
  - 发现重复错误模式时
  - 找到更好路径时

决策命令：
  python3 /root/.openclaw/shared-memory/skill-graph/skill-decider.py \
    --input "用户纠正内容" --list  # 列出现有技能
  
  python3 /root/.openclaw/shared-memory/skill-graph/skill-decider.py \
    --input "用户纠正内容" \
    --name "技能名" --description "描述" \
    --trigger "触发" --behavior "规范"

技能模板：
  /root/.openclaw/shared-memory/skill-graph/.templates/skill-card-template.md
```

---

## 自动化机制（机器执行，人不读）

| 文件 | 作用 | 人要不要读 |
|------|------|-----------|
| rule_enforcer.py | 执行检查 | ❌ 不读 |
| metrics.py | 追踪遵循率 | ✅ 只看报告 |
| error-patterns.md | 错误记录 | ✅ 只看过3次以上的 |
| skill-router.json | 技能路由 | ❌ 不读 |

---

## 验证方法（只有这一句）

```bash
python3 /root/.openclaw/shared-memory/rule-enforcement/rule_enforcer.py check "<任务>"
```

如果输出包含 `enforced` 或 `violations`，先处理再继续。

---

## 规则文件大小控制

| 文件 | 最大字数 |
|------|----------|
| Evolution-Rules.md | ≤ 2000字 |
| 任何规则文件 | ≤ 5000字 |

超过就拆分，不合并。

---

## 最后更新
- 2026-04-30 精简版
