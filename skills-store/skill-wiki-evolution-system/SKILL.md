---
name: "skill-wiki-evolver"
description: "技能知识库进化引擎。当用户说'把XXX加入YYY知识库'、'入某技能知识库'、'投喂知识到某技能'时触发。支持从文章URL、文本、文件中提取知识，通过LLM编译成结构化词条（概念/模式/反模式/最佳实践），自动缝合到SKILL.md，实现技能的复利式进化。适用场景：持续积累某个技能的经验教训、沉淀最佳实践、构建技能专属知识图谱、让技能文档像Wiki一样不断生长。六代理共享，支持自然语言调用。"
metadata: { "openclaw": { "emoji": "🧬" } }
---

# 技能知识库进化引擎

让每个技能文档像Wiki一样持续进化，通过投喂知识实现复利增长。

## 何时使用此技能

- 当你想把一篇文章、案例、教训加入某个技能的知识库时
- 当你需要让某个技能持续积累经验、沉淀最佳实践时
- 当你想构建某个技能的专属知识图谱时
- 当你说"把XXX加入YYY知识库"、"入某技能知识库"、"投喂知识"时

## 实现步骤

### 1. 初始化技能Wiki结构

为目标技能创建知识库目录：

```bash
skill evolve <skill-name> init
```

这会创建以下目录结构：
```
skill-name/
├── SKILL.md              # 技能主文档
├── wiki/                 # 知识库（新增）
│   ├── raw/             # 原始投喂资料
│   ├── compiled/        # LLM编译后的结构化知识
│   │   ├── concepts/    # 概念词条
│   │   ├── patterns/    # 设计模式
│   │   ├── anti-patterns/  # 反模式
│   │   └── best-practices/ # 最佳实践
│   └── index.md         # 知识图谱索引
└── scripts/
    └── evolve.py        # 进化脚本
```

**为什么这样设计**：参考Karpathy的个人知识库方案，将原始资料和编译后的结构化知识分离，便于LLM读取和维护。

### 2. 投喂知识（Feed）

支持三种投喂方式：

```bash
# 从URL投喂（自动调用wechat-reader等技能）
skill evolve <skill-name> feed <url>

# 从文本投喂
skill evolve <skill-name> feed --text "今天遇到的坑：..."

# 从文件投喂
skill evolve <skill-name> feed --file case-study.md
```

投喂后的文件会保存到 `wiki/raw/`，带时间戳和来源标记。

**为什么需要保留原始资料**：LLM编译可能会丢失细节，保留原文便于后续重新编译或人工查阅。

### 3. LLM编译知识（Compile）

```bash
skill evolve <skill-name> compile
```

LLM会从 `wiki/raw/` 中读取新资料，提炼出：
- **核心概念**：定义、用途、关联
- **设计模式**：成功案例、适用场景
- **反模式**：失败案例、避坑指南
- **最佳实践**：经验总结、推荐做法

编译结果保存到 `wiki/compiled/` 对应目录，并更新 `wiki/index.md`。

**为什么需要编译**：原始资料往往冗长且结构松散，LLM编译后的结构化词条更易于检索和复用。

**重要**：由于OpenClaw不支持直接调用LLM API，采用文件交互方案：
1. 脚本生成LLM请求文件 `/tmp/llm_request_XXX.txt`
2. 主会话读取请求并完成推理
3. 主会话将结果写入 `/tmp/llm_response_XXX.json`
4. 脚本继续编译流程

### 4. 缝合到SKILL.md（Stitch）

```bash
skill evolve <skill-name> stitch
```

将 `wiki/compiled/` 中的精华内容按优先级缝合到SKILL.md，在文档末尾添加"延伸阅读：Wiki知识库"章节，包含：
- 核心概念列表（带链接）
- 设计模式列表（带链接）
- 反模式列表（带链接）
- 最佳实践列表（带链接）
- 统计信息（知识条数、最后更新时间）

**为什么不直接把所有内容塞进SKILL.md**：保持SKILL.md简洁（<500行），详细内容通过链接指向wiki/compiled/，符合渐进式披露原则。

**幂等性保证**：多次执行stitch不会重复追加内容，而是替换已有的"延伸阅读"章节。

### 5. 完整进化流程

一次性执行投喂→编译→缝合：

```bash
# 投喂文章
skill evolve tdx-main-formula-generator feed \
  "https://mp.weixin.qq.com/s/C88_fGo3bjZ_nU9K2_PhOQ"

# LLM编译（需要主会话协助）
skill evolve tdx-main-formula-generator compile
# 输出：已生成LLM请求: /tmp/llm_request_xxx.txt

# 主会话读取请求并完成推理
cat /tmp/llm_request_xxx.txt
# 主会话将JSON结果写入响应文件
echo '{...}' > /tmp/llm_response_xxx.json

# 继续编译
skill evolve tdx-main-formula-generator compile \
  --response /tmp/llm_response_xxx.json

# 缝合到SKILL.md
skill evolve tdx-main-formula-generator stitch
```

## 陷阱与解决方案

### ❌ 陷阱1：LLM编译时重复提炼相同内容

**现象**：投喂两篇不同的文章，但LLM编译出的知识词条标题和内容几乎相同。

**原因**：LLM编译时没有读取已有的 `wiki/compiled/` 内容，导致无法识别新旧知识的差异。

**✅ 解决方案**：
1. 编译前先读取 `wiki/index.md`，获取已有知识列表
2. 在LLM Prompt中明确说明"避免与已有知识重复"
3. 编译后自动去重，合并相似词条

### ❌ 陷阱2：多次执行stitch导致重复追加

**现象**：每次执行 `skill evolve <skill-name> stitch` 都会在SKILL.md末尾追加新的"延伸阅读"章节。

**原因**：正则匹配失败，无法识别已有的"延伸阅读"章节。

**✅ 解决方案**：
修复正则表达式，正确匹配章节边界：
```python
# 错误的正则（匹配失败）
pattern = r"## 延伸阅读:Wiki 知识库.*?(?=\n##|\Z)"

# 正确的正则（匹配成功）
pattern = r"---\n\n## 延伸阅读:Wiki 知识库.*?(?=\n---|\Z)"
```

关键点：章节前后都有 `---` 分隔符，需要包含在匹配模式中。

### ❌ 陷阱3：微信文章读取失败

**现象**：调用 `wechat-reader` 技能时返回空内容或验证码页面。

**原因**：
1. User-Agent不正确
2. 缺少必要的请求头（Referer、Accept等）
3. 触发微信的反爬虫机制

**✅ 解决方案**：
使用Node.js脚本模拟真实浏览器请求：
```javascript
const headers = {
  'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
  'Referer': 'https://mp.weixin.qq.com/',
  'Accept': 'text/html,application/xhtml+xml',
  'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
};
```

如果仍然失败，使用Python + Playwright作为Fallback。

### ❌ 陷阱4：一开始就给所有技能建Wiki

**现象**：为所有技能都创建wiki目录，但大部分都是空的。

**原因**：贪多嚼不烂，前期精力分散。

**✅ 解决方案**：
从1-2个高频技能开始（如 `tdx-main-formula-generator`、`feishu-bitable`），等这些技能的Wiki成熟后再扩展到其他技能。

## 核心代码与配置

### evolve.py 核心逻辑

```python
#!/usr/bin/env python3
"""
技能知识库进化引擎
基于Karpathy的个人知识库方案改造
"""

import os
import sys
import json
import shutil
import hashlib
from pathlib import Path
from datetime import datetime

class SkillEvolver:
    def __init__(self, skill_name):
        self.skill_name = skill_name
        self.skill_path = Path(f"/root/openclaw/skills/{skill_name}")
        self.wiki_path = self.skill_path / "wiki"
        self.raw_path = self.wiki_path / "raw"
        self.compiled_path = self.wiki_path / "compiled"
        
    def init(self):
        """初始化Wiki结构"""
        dirs = [
            self.wiki_path,
            self.raw_path,
            self.compiled_path / "concepts",
            self.compiled_path / "patterns",
            self.compiled_path / "anti-patterns",
            self.compiled_path / "best-practices"
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)
        
        # 创建索引文件
        index_file = self.wiki_path / "index.md"
        if not index_file.exists():
            index_file.write_text("# 知识图谱索引\n\n")
        
        print(f"✅ 已为 {self.skill_name} 初始化Wiki结构")
    
    def feed(self, source, content_type="url"):
        """投喂知识"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        
        if content_type == "url":
            # 调用wechat-reader或其他技能获取内容
            content = self._fetch_url(source)
            filename = f"feed-{timestamp}-{self._url_to_filename(source)}.md"
        elif content_type == "text":
            content = source
            filename = f"feed-{timestamp}-text.md"
        elif content_type == "file":
            content = Path(source).read_text()
            filename = f"feed-{timestamp}-{Path(source).name}"
        
        # 保存到raw目录
        raw_file = self.raw_path / filename
        raw_file.write_text(f"# 投喂时间: {timestamp}\n\n{content}")
        
        print(f"✅ 已投喂知识: {raw_file}")
        return raw_file
    
    def compile(self, llm_response_file=None):
        """LLM编译知识"""
        if llm_response_file:
            # 继续编译流程
            response = json.loads(Path(llm_response_file).read_text())
            self._save_compiled_knowledge(response)
            print("✅ 知识编译完成")
            return
        
        # 生成LLM请求
        raw_files = list(self.raw_path.glob("*.md"))
        if not raw_files:
            print("⚠️  没有待编译的原始资料")
            return
        
        # 读取最新的原始资料
        latest_file = max(raw_files, key=lambda f: f.stat().st_mtime)
        raw_content = latest_file.read_text()
        
        # 读取当前SKILL.md摘要
        skill_md = self.skill_path / "SKILL.md"
        skill_summary = skill_md.read_text()[:500] if skill_md.exists() else ""
        
        # 生成LLM请求
        request = self._generate_llm_request(raw_content, skill_summary)
        request_file = f"/tmp/llm_request_{timestamp}.txt"
        Path(request_file).write_text(request)
        
        print(f"✅ 已生成LLM请求: {request_file}")
        print(f"请在主会话中读取此文件，完成推理后将结果写入:")
        print(f"   /tmp/llm_response_{timestamp}.json")
        print(f"然后执行: skill evolve {self.skill_name} compile --response /tmp/llm_response_{timestamp}.json")
    
    def stitch(self):
        """缝合到SKILL.md"""
        skill_md = self.skill_path / "SKILL.md"
        if not skill_md.exists():
            print("⚠️  SKILL.md 不存在")
            return
        
        # 读取编译后的知识
        knowledge = self._load_compiled_knowledge()
        
        # 生成延伸阅读章节
        extension = self._generate_extension_section(knowledge)
        
        # 读取当前SKILL.md
        content = skill_md.read_text()
        
        # 检查是否已有延伸阅读章节（幂等性）
        pattern = r"---\n\n## 延伸阅读:Wiki 知识库.*?(?=\n---|\Z)"
        if re.search(pattern, content, re.DOTALL):
            # 替换已有章节
            content = re.sub(pattern, f"---\n\n{extension}", content, flags=re.DOTALL)
        else:
            # 追加新章节
            content += f"\n\n---\n\n{extension}\n\n---"
        
        # 写回SKILL.md
        skill_md.write_text(content)
        print(f"✅ 已缝合知识到 {skill_md}")
    
    def _generate_llm_request(self, raw_content, skill_summary):
        """生成LLM编译请求"""
        return f"""你是一个技能知识库编译器。

任务：从以下原始资料中提炼结构化知识。

原始资料：
{raw_content}

当前技能：{self.skill_name}
当前SKILL.md摘要：
{skill_summary}

请提炼：
1. 核心概念（Concepts）：定义、用途、关联
2. 设计模式（Patterns）：成功案例、适用场景
3. 反模式（Anti-Patterns）：失败案例、避坑指南
4. 最佳实践（Best Practices）：经验总结、推荐做法

输出格式：JSON
{{
  "concepts": [
    {{"title": "概念名", "content": "详细说明", "tags": ["标签1"], "related": ["相关概念"]}}
  ],
  "patterns": [...],
  "anti_patterns": [...],
  "best_practices": [...]
}}
"""
    
    def _save_compiled_knowledge(self, response):
        """保存编译后的知识"""
        for category, items in response.items():
            category_path = self.compiled_path / category.replace("_", "-")
            for item in items:
                filename = f"{self._slugify(item['title'])}.md"
                filepath = category_path / filename
                
                content = f"# {item['title']}\n\n"
                content += f"{item['content']}\n\n"
                content += f"**标签**: {', '.join(item['tags'])}\n\n"
                if item.get('related'):
                    content += f"**相关**: {', '.join(item['related'])}\n"
                
                filepath.write_text(content)
        
        # 更新索引
        self._update_index()
    
    def _generate_extension_section(self, knowledge):
        """生成延伸阅读章节"""
        section = "## 延伸阅读:Wiki 知识库\n\n"
        
        for category, items in knowledge.items():
            if not items:
                continue
            
            category_name = {
                "concepts": "核心概念",
                "patterns": "设计模式",
                "anti-patterns": "反模式",
                "best-practices": "最佳实践"
            }.get(category, category)
            
            section += f"### {category_name} ({len(items)}条)\n"
            for item in items:
                section += f"- [{item['title']}](wiki/compiled/{category}/{item['file']})\n"
            section += "\n"
        
        total = sum(len(items) for items in knowledge.values())
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        section += f"**统计**: {total} 条知识 | 最后更新: {timestamp}\n"
        
        return section
```

### LLM编译Prompt模板

```
你是一个技能知识库编译器。

任务：从以下原始资料中提炼结构化知识。

原始资料：
{raw_content}

当前技能：{skill_name}
当前SKILL.md摘要：
{skill_summary}

请提炼：
1. 核心概念（Concepts）：定义、用途、关联
2. 设计模式（Patterns）：成功案例、适用场景
3. 反模式（Anti-Patterns）：失败案例、避坑指南
4. 最佳实践（Best Practices）：经验总结、推荐做法

输出格式：JSON
{
  "concepts": [
    {"title": "概念名", "content": "详细说明", "tags": ["标签1"], "related": ["相关概念"]}
  ],
  "patterns": [...],
  "anti_patterns": [...],
  "best_practices": [...]
}
```

### 六代理共享协议

在 `AGENTS.md` 中添加以下规则：

```markdown
### Skill Wiki 规则

当用户说"把XXX加入YYY知识库"或"入XXX技能知识库"时：

1. **识别目标技能**
   - 从用户输入中提取技能名称
   - 验证技能是否存在 wiki/ 目录
   
2. **提取知识来源**
   - URL: 调用 wechat-reader 或 web-search
   - 文本: 直接保存
   - 文件: 读取内容
   
3. **执行进化流程**
   ```bash
   skill evolve <skill-name> feed <source>
   skill evolve <skill-name> compile
   skill evolve <skill-name> stitch
   ```
   
4. **报告结果**
   - 投喂成功: "✅ 已将XXX加入YYY知识库"
   - 编译成功: "✅ 已提炼出N条新知识"
   - 缝合成功: "✅ 已更新SKILL.md"
```

## 环境与前置条件

- **Python**: 3.8+
- **依赖**: 无额外依赖（使用标准库）
- **权限**: 需要读写 `/root/openclaw/skills/` 目录
- **LLM**: 需要主会话协助完成知识编译（文件交互方案）

## 配套文件

- `scripts/evolve.py` — 核心进化引擎脚本
- `SKILL_WIKI_PROTOCOL.md` — 六代理共享协议文档

## Companion files

- `scripts/read_wechat_article.js` — automation script
- `scripts/evolve.py` — automation script