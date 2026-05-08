# 六代理共享协议 - 技能 Wiki 投喂

**生效时间**: 2026-05-04
**适用范围**: 所有六代理 (general-agent, trend-agent, stock-analyst-agent, writer-agent, cognitive-agent, tech-explorer-agent)

---

## 🎯 核心理念

**技能 Wiki 投喂**是一个全局共享机制,允许任何代理向任何技能投喂知识,实现技能的持续进化和复利增长。

---

## 📋 触发词识别

### 标准触发词

```
"把这篇文章加入 <技能名> 知识库"
"投喂这个案例到 <技能名>"
"让 <技能名> 技能学习这个最佳实践"
"入 <技能名> 知识库：<内容>"
```

### 技能名模糊匹配

| 用户输入 | 匹配技能 |
|---------|---------|
| tdx / 通达信 | tdx-main-formula-generator |
| wechat / 微信 | wechat-reader |
| feishu / 飞书 | feishu-bitable |
| bitable / 多维表格 | feishu-bitable |
| calendar / 日历 | feishu-calendar |
| stock / 股票 | stock-analysis |
| trend / 趋势 | trend-aggregator |

---

## 🚀 执行流程

### Step 1: 识别意图

从用户消息中提取:
- **技能名**: 目标技能的名称或别名
- **内容**: URL / 文本 / 文件路径

### Step 2: 查找技能

使用模糊匹配查找技能路径:

```bash
# 方法 1: 直接匹配
ls ~/.openclaw/skills/ | grep -i "<技能名>"

# 方法 2: 使用 skill_search
python3 /root/.openclaw/scripts/skill_search.py "<技能名>"
```

### Step 3: 投喂知识

```bash
python3 ~/.openclaw/skills/skill-wiki-evolver/scripts/evolve.py \
  --skill <技能名> \
  --feed "<URL>" \
  --auto  # 自动编译+缝合
```

**参数说明**:
- `--feed "<URL>"`: 投喂文章 URL
- `--feed-text "<文本>"`: 投喂纯文本
- `--feed-file "<文件>"`: 投喂本地文件
- `--auto`: 自动执行 feed → compile → stitch 全流程

### Step 4: 反馈结果

向用户报告:
- ✅ 投喂成功
- 📊 知识图谱统计 (新增词条数、总词条数)
- 🔗 Wiki 索引链接

---

## 📊 六代理共享机制

### 共享原则

1. **所有代理都可以向任何技能投喂知识**
2. **投喂的知识立即对所有代理可见**
3. **编译后的知识自动缝合到 SKILL.md**
4. **冲突解决**: 后写入者覆盖,保留 Timeline 记录

### 同步日志

所有投喂操作记录到:
```
/root/.openclaw/shared-memory/skill-wiki-sync.log
```

日志格式:
```
2026-05-04 06:51:00 | tech-explorer-agent | tdx-main-formula-generator | feed | https://example.com/article
2026-05-04 06:52:00 | tech-explorer-agent | tdx-main-formula-generator | compile | 新增 3 个词条
2026-05-04 06:53:00 | tech-explorer-agent | tdx-main-formula-generator | stitch | 缝合到 SKILL.md
```

### Capability Index 同步

每次投喂后,自动更新:
```
/root/.openclaw/shared-memory/capability-index.json
```

确保所有代理都能发现新增的知识。

---

## 🛡️ 避坑指南

### 坑一: 技能名匹配失败

**问题**: 用户说"入 tdx 知识库",但找不到技能

**解决**:
1. 先尝试精确匹配: `ls ~/.openclaw/skills/ | grep "^tdx$"`
2. 再尝试模糊匹配: `ls ~/.openclaw/skills/ | grep -i "tdx"`
3. 最后使用 skill_search: `python3 /root/.openclaw/scripts/skill_search.py "tdx"`

### 坑二: URL 下载失败

**问题**: 文章 URL 无法访问或需要登录

**解决**:
1. 提示用户提供文章文本: "请复制文章内容,我直接投喂文本"
2. 或者提示用户提供本地文件: "请把文章保存为 markdown,我读取文件"

### 坑三: 编译后 SKILL.md 过长

**问题**: 缝合后 SKILL.md 超过 500 行

**解决**:
1. 只缝合精华内容 (概念定义、最佳实践)
2. 详细内容用链接指向 `wiki/compiled/`
3. 定期清理过时内容

---

## 📈 评估指标

### 投喂活跃度

- **每日投喂次数**: 所有代理的投喂总次数
- **活跃技能数**: 有投喂记录的技能数量
- **跨代理协作**: 多个代理向同一技能投喂的次数

### 知识积累速度

- **每周新增词条数**: wiki/compiled/ 中的新增文件数
- **知识图谱密度**: 词条之间的反向链接数
- **复用率**: 同一词条被多个技能引用的次数

---

## 🔗 相关文档

- [技能进化引擎 SKILL.md](../SKILL.md)
- [编译 Prompt 模板](compile-prompt.md)
- [缝合 Prompt 模板](stitch-prompt.md)
- [健康检查规则](health-check-rules.md)

---

**规则生效日期**: 2026-05-04
**下次审查日期**: 2026-06-04
