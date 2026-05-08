# 公文技能自动进化 - 快速开始

## 🎯 功能说明

你发送公文链接 + "进化"，系统自动完成：
1. 抓取文章正文
2. 分析结构特征
3. 提取可复用模板
4. 更新技能库
5. 返回进化报告

**完全闭环，无需手动干预！**

## 🚀 使用方法

### 方式 1：在 Hermes 对话中直接使用

```
你: https://mp.weixin.qq.com/s/FonsYNOW5qP3RrLq5k_c6g 作为公文写作技能进化素材

我: [自动执行]
   1. ✅ 识别为技能进化任务
   2. ✅ 抓取微信文章
   3. ✅ 分析结构（辩证关系型理论文章）
   4. ✅ 提取模板
   5. ✅ 更新技能库
   6. ✅ 返回进化报告
```

### 方式 2：命令行直接运行

```bash
# 第一步：抓取并生成分析提示词
python3 ~/.hermes/skills/official-document-skill-evolution/scripts/evolve.py \
  --url "https://mp.weixin.qq.com/s/FonsYNOW5qP3RrLq5k_c6g"

# 输出：
# 📥 正在抓取文章...
# ✅ 文章抓取成功
# 🔍 正在分析文章结构...
# ⚠️  需要 LLM 分析，提示词已保存到: ~/.hermes-profiles/writing/skill-evolution/analysis/prompt_xxx.txt

# 第二步：将提示词发送给 LLM，保存响应为 analysis.json

# 第三步：使用分析结果完成进化
python3 ~/.hermes/skills/official-document-skill-evolution/scripts/evolve.py \
  --url "https://mp.weixin.qq.com/s/FonsYNOW5qP3RrLq5k_c6g" \
  --analysis analysis.json

# 输出：
# ✅ 进化完成！
# 📊 查看完整报告: ~/.hermes-profiles/writing/skill-evolution/reports/report_xxx.md
```

## 📋 触发词

在 Hermes 对话中，以下任一组合都会触发自动进化：

- `<URL> + 进化`
- `<URL> + 素材`
- `<URL> + 技能进化`
- `<URL> + 进化素材`
- `<URL> + 吸收`
- `<URL> + 沉淀`
- `<URL> + 作为公文写作技能进化素材`

## 🔄 完整闭环流程

```
用户输入
  ↓
[自动] 识别链接类型（微信/人民网/通用）
  ↓
[自动] 调用对应抓取器（wechat-reader / curl+pandoc）
  ↓
[自动] 生成结构分析提示词
  ↓
[LLM] 分析文章结构，返回 JSON
  ↓
[自动] 提取结构模板
  ↓
[自动] 判断是否新子型
  ↓
[自动] 更新技能库文件
  ↓
[自动] 生成进化报告
  ↓
返回给用户
```

## 📊 输出文件

所有文件保存在 `~/.hermes-profiles/writing/skill-evolution/`：

```
skill-evolution/
├── articles/           # 抓取的原文
│   └── wechat_20260423_143052.md
├── analysis/          # 结构分析结果
│   ├── prompt_20260423_143052.txt
│   └── analysis_20260423_143052.json
├── templates/         # 提取的模板草稿
│   └── template-dialectical-relationship-article.md
└── reports/           # 进化报告
    └── report_20260423_143052.md
```

## ✅ 验证闭环

### 测试用例 1：微信公众号文章

```
输入: https://mp.weixin.qq.com/s/FonsYNOW5qP3RrLq5k_c6g 进化

预期输出:
✅ 抓取成功（标题：好政绩面面观之四：既要立足一域，也要胸怀全局）
✅ 识别为辩证关系型理论文章
✅ 提取结构：立足一域 ↔ 胸怀全局
✅ 更新 template-dialectical-relationship-article.md
✅ 返回进化报告
```

### 测试用例 2：人民网文章

```
输入: https://www.peopleapp.com/column/xxx 作为进化素材

预期输出:
✅ 抓取成功
✅ 识别为岗位摆入型学习教育短评
✅ 补充案例到现有模板
✅ 返回进化报告
```

## 🛠️ 手动干预点

虽然目标是完全自动化，但以下环节可能需要人工确认：

1. **LLM 分析**：当前需要手动将提示词发送给 LLM（未来可集成到 Hermes）
2. **新子型确认**：置信度 < 0.7 时，建议人工审核
3. **技能文件更新**：新子型需要手动更新 SKILL.md 的子型列表

## 🔧 故障排查

### 问题 1：wechat-reader 不存在

```bash
# 检查 OpenClaw wechat-reader 是否安装
ls -la ~/.openclaw/skills/wechat-reader/main.js

# 如果不存在，需要先安装 OpenClaw 或手动下载 wechat-reader
```

### 问题 2：抓取超时

```bash
# 增加超时时间（修改 fetch_wechat_article.py）
timeout=60  # 改为 60 秒
```

### 问题 3：LLM 分析失败

```bash
# 手动查看提示词
cat ~/.hermes-profiles/writing/skill-evolution/analysis/prompt_xxx.txt

# 复制到 Hermes 对话中，获取分析结果
# 保存为 analysis.json，然后继续运行
```

## 📈 进化统计

查看已进化的子型：

```bash
# 查看所有进化报告
ls -lh ~/.hermes-profiles/writing/skill-evolution/reports/

# 查看最新报告
cat ~/.hermes-profiles/writing/skill-evolution/reports/report_*.md | tail -100

# 统计进化次数
ls ~/.hermes-profiles/writing/skill-evolution/reports/ | wc -l
```

## 🎓 最佳实践

1. **选择高质量文章**：来自权威媒体（人民日报、求是网、新华社）
2. **避免重复进化**：同一子型不要频繁进化，除非有显著新模式
3. **定期清理**：每月清理低质量或过时的模板
4. **版本管理**：重要更新前创建 Git 提交

## 🚧 已知限制

1. **LLM 依赖**：结构分析需要 LLM，当前未完全自动化
2. **微信反爬**：部分微信文章可能抓取失败，需要备用方案
3. **模板质量**：自动提取的模板需要人工审核和完善

## 🔮 未来改进

1. **集成 LLM**：直接在脚本中调用 Hermes LLM API
2. **批量进化**：支持一次处理多篇文章
3. **对比分析**：自动对比新旧模板，生成差异报告
4. **质量评分**：自动评估文章质量，过滤低质量素材

---

**当前状态**: ✅ 核心闭环已实现，LLM 分析环节需要手动中转

**下一步**: 测试完整流程，验证闭环可用性
