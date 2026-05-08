---
name: "skill-wiki-evolution-system"
description: "技能知识库进化系统。当用户说「把这篇文章加入XX技能知识库」「投喂知识到XX技能」「进化XX技能」或提到任何形式的技能知识积累、技能文档更新、经验沉淀时触发。核心能力：将文章/案例/经验投喂到指定技能的 wiki/ 目录，通过 LLM 自动提炼结构化知识（概念/模式/反模式/最佳实践），缝合到 SKILL.md，实现知识复利增长。支持六代理共享，任何代理都能调用。适用场景包括但不限于：技能文档维护、领域知识积累、最佳实践沉淀、反模式总结、跨技能知识复用。"
metadata: { "openclaw": { "emoji": "🧬" } }
---

# 技能知识库进化系统

让每个技能文档像 Wiki 一样持续进化，通过投喂知识实现复利增长。

## 何时使用此技能

- 用户说「把这篇文章加入XX技能知识库」「投喂知识到XX技能」
- 用户提到「进化XX技能」「更新XX技能文档」
- 用户分享案例/经验/教训，希望沉淀到某个技能
- 用户希望某个技能文档持续积累领域知识
- 任何涉及技能知识积累、经验沉淀、最佳实践总结的场景

## 核心理念

基于 Karpathy 的个人知识库方案，将技能文档从"静态使用说明"升级为"活的知识库"：

```
投喂知识 → LLM 提炼 → 缝合到 SKILL.md → 使用验证 → 持续进化 → 复利增长
```

每个技能不再只是使用说明书，而是一个可持续进化的知识 Wiki。

## 技能 Wiki 目录结构

```
skill-name/
├── SKILL.md                    # 核心使用指南（保持简洁）
├── wiki/                       # 技能知识库（新增）
│   ├── raw/                    # 原始投喂资料
│   │   ├── article-001.md      # 相关文章
│   │   ├── case-002.md         # 实战案例
│   │   └── error-003.md        # 失败教训
│   ├── compiled/               # LLM 编译后的结构化知识
│   │   ├── concepts/           # 概念词条
│   │   ├── patterns/           # 设计模式
│   │   ├── anti-patterns/      # 反模式
│   │   └── best-practices/     # 最佳实践
│   ├── index.md                # 知识图谱索引
│   └── .compiled_files         # 编译状态追踪
├── evolution.json              # 进化记录
└── scripts/
    └── evolve.py               # 技能进化脚本
```

## 使用步骤

### 1. 投喂知识（Feed）

将文章、案例、经验投喂到技能知识库：

```bash
# 投喂网页文章
cd /root/openclaw/skills/skill-wiki-evolver
./scripts/evolve.py <技能名> --feed --url "https://example.com/article"

# 投喂本地文件
./scripts/evolve.py <技能名> --feed --file "case-study.md"

# 投喂文本内容
./scripts/evolve.py <技能名> --feed --text "今天遇到的坑：..."
```

**为什么这样做**：原始资料保存在 `wiki/raw/` 目录，带时间戳和来源标记，确保知识可追溯。

### 2. LLM 编译知识（Compile）

LLM 自动从原始资料中提炼结构化知识：

```bash
# 编译所有未处理的原始资料
./scripts/evolve.py <技能名> --compile
```

**编译过程**：
1. 脚本读取 `wiki/raw/` 中未编译的文件
2. 生成 LLM 编译请求，保存到 `/tmp/llm_compile_request_<timestamp>.txt`
3. 脚本退出，返回状态码 42（表示需要 LLM 介入）
4. 主会话 LLM 读取请求，完成推理，生成 JSON 结果
5. 主会话 LLM 将结果保存到 `/tmp/llm_compile_response_<timestamp>.json`
6. 主会话 LLM 调用 `--compile-continue` 继续编译流程
7. 脚本读取 JSON 结果，保存到 `wiki/compiled/` 对应目录
8. 更新 `wiki/index.md` 知识图谱索引

**为什么这样做**：LLM 能够识别领域特定的概念、模式、反模式和最佳实践，比简单的关键词匹配更准确。文件交互方式避免了复杂的 API 调用，符合 OpenClaw 的设计哲学。

### 3. 继续编译（Compile Continue）

当 LLM 完成推理后，继续编译流程：

```bash
./scripts/evolve.py <技能名> --compile-continue /tmp/llm_compile_response_<timestamp>.json
```

**为什么需要这一步**：编译过程分为两阶段——生成请求和处理响应。这样设计让 LLM 推理和文件操作解耦，更灵活可靠。

### 4. 缝合到 SKILL.md（Stitch）

将编译后的知识精华缝合到技能文档：

```bash
./scripts/evolve.py <技能名> --stitch
```

**缝合逻辑**：
- 读取 `wiki/compiled/` 中的所有知识词条
- 按优先级插入 SKILL.md 对应章节
- 保持 SKILL.md 简洁（< 500 行）
- 详细内容用链接指向 `wiki/compiled/`
- 更新知识库统计信息

**为什么这样做**：SKILL.md 保持简洁易读，详细内容按需查阅，避免文档膨胀。

### 5. 健康检查（Health Check）

定期检查知识库健康度：

```bash
./scripts/evolve.py <技能名> --health-check
```

**检查内容**：
- 发现矛盾信息
- 识别缺失内容
- 建议新主题
- 清理过时内容

**为什么需要这一步**：知识库会随时间积累冗余和矛盾，定期维护确保质量。

## 完整工作流示例

以通达信指标编写技能为例：

```bash
# 1. 投喂一篇关于通达信最佳实践的文章
cd /root/openclaw/skills/skill-wiki-evolver
./scripts/evolve.py tdx-main-formula-generator --feed --text "通达信编写最佳实践：
1. 避免使用未来函数（如 WINNER、COST）
2. 优先使用内置函数而非自定义函数
3. 注意数据对齐问题
4. 合理使用 REF 函数引用历史数据"

# 2. 编译知识（生成 LLM 请求）
./scripts/evolve.py tdx-main-formula-generator --compile
# 脚本输出：LLM 编译请求已保存到 /tmp/llm_compile_request_20260503_235959.txt

# 3. 主会话 LLM 读取请求并完成推理
# （这一步由主会话 LLM 自动完成，用户无感知）

# 4. 继续编译（处理 LLM 响应）
./scripts/evolve.py tdx-main-formula-generator --compile-continue /tmp/llm_compile_response_20260503_235959.json
# 脚本输出：编译完成，生成 4 个概念、3 个模式、2 个反模式、5 个最佳实践

# 5. 缝合到 SKILL.md
./scripts/evolve.py tdx-main-formula-generator --stitch
# 脚本输出：已将 14 条知识缝合到 SKILL.md

# 6. 验证结果
cat /root/openclaw/skills/tdx-main-formula-generator/SKILL.md
# 可以看到新增的"延伸阅读"章节，包含指向 wiki/compiled/ 的链接
```

## 陷阱与解决方案

### ❌ 陷阱一：LLM 编译时提取的知识类别重复

**问题**：投喂多篇文章后，LLM 总是提取相同的知识类别（如"持续投喂""知识积累"），而忽略领域特定的知识。

**原因**：早期版本使用硬编码的关键词匹配，没有真正调用 LLM。

**解决方案**：
1. 改用文件交互方式调用 LLM，确保真正的语义理解
2. 在编译 prompt 中明确要求提取"领域特定"的知识
3. 提供当前技能的上下文（SKILL.md 摘要），让 LLM 理解技能的专业领域

### ❌ 陷阱二：编译多个文件时响应文件被提前删除

**问题**：当 `wiki/raw/` 中有多个未编译文件时，处理第一个文件后删除响应文件，导致第二个文件无法处理。

**原因**：早期设计中，一个响应文件被用于处理所有原始文件。

**解决方案**：
1. 改为"一个响应文件对应一个原始文件"的设计
2. 使用 `.compiled_files` 追踪已编译文件，避免重复处理
3. 每次只处理一个文件，处理完成后标记为已编译

### ❌ 陷阱三：目录名不一致（下划线 vs 连字符）

**问题**：JSON 中的 key 使用下划线（`anti_patterns`），但实际目录使用连字符（`anti-patterns`），导致文件保存失败。

**原因**：Python 变量命名习惯（下划线）与文件系统命名习惯（连字符）不一致。

**解决方案**：
在 `_save_compiled` 函数中添加映射：
```python
category_dir_map = {
    'concepts': 'concepts',
    'patterns': 'patterns',
    'anti_patterns': 'anti-patterns',
    'best_practices': 'best-practices'
}
```

### ❌ 陷阱四：一开始就想给所有技能建 Wiki

**问题**：试图一次性为所有技能建立知识库，导致工作量巨大、难以维护。

**原因**：过度设计，忽略了"从小做起"的原则。

**解决方案**：
1. 从 1-2 个高频技能开始（如 `tdx-main-formula-generator`、`wechat-reader`）
2. 验证流程可行后，再逐步扩展到其他技能
3. 优先选择"知识密集型"技能，而非"操作密集型"技能

## 核心代码

### LLM 编译 Prompt 模板

```python
prompt = f"""你是一个技能知识库编译器。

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

要求：
- 提取"领域特定"的知识，而非通用的知识管理概念
- 每条知识必须包含：标题、描述、示例（如果有）
- 概念需要明确定义和用途
- 模式需要说明适用场景和实现方式
- 反模式需要说明问题和解决方案
- 最佳实践需要说明原因和效果

输出格式：JSON
{{
  "concepts": [
    {{"title": "概念名", "description": "定义和用途", "example": "示例（可选）"}}
  ],
  "patterns": [
    {{"title": "模式名", "description": "适用场景和实现", "example": "代码示例（可选）"}}
  ],
  "anti_patterns": [
    {{"title": "反模式名", "description": "问题和解决方案", "example": "错误示例（可选）"}}
  ],
  "best_practices": [
    {{"title": "实践名", "description": "原因和效果", "example": "实施方法（可选）"}}
  ]
}}
"""
```

### 编译状态追踪

使用 `.compiled_files` 文件追踪已编译的原始文件：

```python
def _is_compiled(self, raw_file):
    """检查文件是否已编译"""
    compiled_marker = self.wiki_path / '.compiled_files'
    if not compiled_marker.exists():
        return False
    
    with open(compiled_marker, 'r') as f:
        compiled_files = f.read().splitlines()
    
    return raw_file.name in compiled_files

def _mark_compiled(self, raw_file):
    """标记文件为已编译"""
    compiled_marker = self.wiki_path / '.compiled_files'
    with open(compiled_marker, 'a') as f:
        f.write(f"{raw_file.name}\n")
```

### 缝合逻辑

```python
def stitch(self):
    """缝合编译后的知识到 SKILL.md"""
    skill_md = self.skill_path / 'SKILL.md'
    
    # 读取现有 SKILL.md
    with open(skill_md, 'r') as f:
        content = f.read()
    
    # 统计编译后的知识
    stats = self._count_compiled_knowledge()
    
    # 生成延伸阅读章节
    extension_section = self._generate_extension_section(stats)
    
    # 检查是否已有延伸阅读章节
    if '## 延伸阅读' in content:
        # 替换现有章节
        content = re.sub(
            r'## 延伸阅读.*?(?=\n## |\Z)',
            extension_section,
            content,
            flags=re.DOTALL
        )
    else:
        # 追加新章节
        content += '\n\n' + extension_section
    
    # 写回 SKILL.md
    with open(skill_md, 'w') as f:
        f.write(content)
```

## 环境与前置条件

- **Python 版本**：3.8+
- **依赖库**：无（使用标准库）
- **权限要求**：对技能目录有读写权限
- **OpenClaw 版本**：支持文件交互的任意版本

## 配套文件

- `scripts/evolve.py` — 技能进化核心引擎，处理投喂、编译、缝合、健康检查
- `AGENTS.md` — 六代理共享协议，定义"入某技能知识库"的触发规则

## Companion files

- `scripts/evolve.py` — automation script
- `references/karpathy-llm-wiki-system.md` — reference documentation
- `references/skill-wiki-architecture.md` — reference documentation
- `references/llm-compilation-prompts.md` — reference documentation

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.