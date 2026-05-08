#!/usr/bin/env python3
"""
技能知识库进化引擎
基于Karpathy的个人知识库方案改造

使用方式:
  skill evolve <skill-name> init          # 初始化Wiki结构
  skill evolve <skill-name> feed <url>    # 投喂URL
  skill evolve <skill-name> feed --text "..."  # 投喂文本
  skill evolve <skill-name> feed --file path   # 投喂文件
  skill evolve <skill-name> compile       # LLM编译知识
  skill evolve <skill-name> stitch        # 缝合到SKILL.md
"""

import os
import sys
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
import re
import hashlib

class SkillEvolver:
    def __init__(self, skill_name):
        self.skill_name = skill_name
        self.skill_dir = Path(f"~/.openclaw/skills/{skill_name}").expanduser()
        self.wiki_dir = self.skill_dir / "wiki"
        self.raw_dir = self.wiki_dir / "raw"
        self.compiled_dir = self.wiki_dir / "compiled"
        self.skill_md = self.skill_dir / "SKILL.md"
        self.index_md = self.wiki_dir / "index.md"

    def init(self):
        """初始化Wiki结构"""
        dirs = [
            self.wiki_dir,
            self.raw_dir,
            self.compiled_dir / "concepts",
            self.compiled_dir / "patterns",
            self.compiled_dir / "anti-patterns",
            self.compiled_dir / "best-practices"
        ]
        
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)
        
        if not self.index_md.exists():
            self.index_md.write_text("# 知识图谱索引\n\n自动生成，请勿手动编辑。\n")
        
        print(f"✅ Wiki结构已初始化: {self.wiki_dir}")

    def feed(self, source, source_type="url"):
        """投喂知识"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if source_type == "url":
            # 调用微信阅读脚本
            result = subprocess.run(
                ["node", "read_wechat_article.js", source],
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                print(f"❌ 读取失败: {result.stderr}")
                return
            content = result.stdout
            source_hash = hashlib.md5(source.encode()).hexdigest()[:8]
            filename = f"{timestamp}_url_{source_hash}.md"
        
        elif source_type == "text":
            content = source
            filename = f"{timestamp}_text.md"
        
        elif source_type == "file":
            content = Path(source).read_text()
            filename = f"{timestamp}_file_{Path(source).stem}.md"
        
        output_path = self.raw_dir / filename
        output_path.write_text(f"---\nsource: {source}\ntype: {source_type}\ntimestamp: {timestamp}\n---\n\n{content}")
        print(f"✅ 已保存到: {output_path}")

    def compile(self, response_file=None):
        """LLM编译知识"""
        # 读取所有raw文件
        raw_files = list(self.raw_dir.glob("*.md"))
        if not raw_files:
            print("❌ 没有待编译的资料")
            return
        
        # 读取已有知识索引
        existing_knowledge = self._read_index()
        
        # 生成LLM请求
        if response_file is None:
            request_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            request_file = f"/tmp/llm_request_{request_id}.txt"
            
            raw_content = "\n\n---\n\n".join([f.read_text() for f in raw_files])
            
            prompt = f"""请从以下资料中提炼结构化知识:

{raw_content}

已有知识索引:
{json.dumps(existing_knowledge, ensure_ascii=False, indent=2)}

请提炼出:
1. 核心概念 (concepts): 定义、用途、关联
2. 设计模式 (patterns): 成功案例、适用场景
3. 反模式 (anti-patterns): 失败案例、避坑指南
4. 最佳实践 (best-practices): 经验总结、推荐做法

要求:
- 避免与已有知识重复
- 每个词条包含: title, content, tags, related_links
- 返回JSON格式
"""
            
            Path(request_file).write_text(prompt)
            print(f"✅ 已生成LLM请求: {request_file}")
            print("请在主会话中读取此文件，完成推理后将结果写入:")
            print(f"   /tmp/llm_response_{request_id}.json")
            print(f"\n然后执行: skill evolve {self.skill_name} compile --response /tmp/llm_response_{request_id}.json")
            return
        
        # 处理LLM响应
        response = json.loads(Path(response_file).read_text())
        
        for category in ["concepts", "patterns", "anti-patterns", "best-practices"]:
            if category in response:
                for item in response[category]:
                    self._save_compiled_item(category, item)
        
        self._update_index()
        print("✅ 编译完成")

    def stitch(self):
        """缝合到SKILL.md"""
        if not self.skill_md.exists():
            print("❌ SKILL.md不存在")
            return
        
        skill_content = self.skill_md.read_text()
        
        # 生成延伸阅读章节
        wiki_section = self._generate_wiki_section()
        
        # 替换或追加
        pattern = r"---\n\n## 延伸阅读:Wiki 知识库.*?(?=\n---|\Z)"
        if re.search(pattern, skill_content, re.DOTALL):
            new_content = re.sub(pattern, f"---\n\n{wiki_section}", skill_content, flags=re.DOTALL)
        else:
            new_content = skill_content.rstrip() + f"\n\n---\n\n{wiki_section}"
        
        self.skill_md.write_text(new_content)
        print("✅ 已缝合到SKILL.md")

    def _read_index(self):
        """读取知识索引"""
        if not self.index_md.exists():
            return {}
        content = self.index_md.read_text()
        # 简单解析markdown列表
        knowledge = {"concepts": [], "patterns": [], "anti-patterns": [], "best-practices": []}
        current_category = None
        for line in content.split("\n"):
            if line.startswith("## "):
                category = line[3:].strip().lower().replace(" ", "-")
                if category in knowledge:
                    current_category = category
            elif line.startswith("- ") and current_category:
                title = re.search(r"\[([^\]]+)\]", line)
                if title:
                    knowledge[current_category].append(title.group(1))
        return knowledge

    def _save_compiled_item(self, category, item):
        """保存编译后的知识词条"""
        filename = f"{item['title'].replace(' ', '-').lower()}.md"
        path = self.compiled_dir / category / filename
        
        content = f"""# {item['title']}

{item['content']}

## 标签
{', '.join(item.get('tags', []))}

## 相关链接
{chr(10).join(['- ' + link for link in item.get('related_links', [])])}
"""
        path.write_text(content)

    def _update_index(self):
        """更新知识索引"""
        index_content = "# 知识图谱索引\n\n"
        
        for category in ["concepts", "patterns", "anti-patterns", "best-practices"]:
            category_dir = self.compiled_dir / category
            if category_dir.exists():
                files = list(category_dir.glob("*.md"))
                if files:
                    index_content += f"## {category.replace('-', ' ').title()}\n\n"
                    for f in sorted(files):
                        title = f.stem.replace('-', ' ').title()
                        index_content += f"- [{title}](compiled/{category}/{f.name})\n"
                    index_content += "\n"
        
        index_content += f"\n---\n最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        self.index_md.write_text(index_content)

    def _generate_wiki_section(self):
        """生成Wiki章节"""
        knowledge = self._read_index()
        total = sum(len(v) for v in knowledge.values())
        
        section = f"""## 延伸阅读:Wiki 知识库

本技能的知识库包含 {total} 条结构化知识，持续进化中。

"""
        
        for category, items in knowledge.items():
            if items:
                section += f"### {category.replace('-', ' ').title()}\n\n"
                for item in items[:5]:  # 只显示前5条
                    section += f"- [{item}](wiki/compiled/{category}/{item.replace(' ', '-').lower()}.md)\n"
                if len(items) > 5:
                    section += f"- ... 共 {len(items)} 条\n"
                section += "\n"
        
        section += f"\n[查看完整知识图谱](wiki/index.md)\n"
        return section

def main():
    if len(sys.argv) < 3:
        print("Usage: skill evolve <skill-name> <command> [args]")
        sys.exit(1)
    
    skill_name = sys.argv[1]
    command = sys.argv[2]
    
    evolver = SkillEvolver(skill_name)
    
    if command == "init":
        evolver.init()
    elif command == "feed":
        if len(sys.argv) < 4:
            print("Usage: skill evolve <skill-name> feed <url|--text|--file> [content]")
            sys.exit(1)
        
        if sys.argv[3] == "--text":
            evolver.feed(sys.argv[4], "text")
        elif sys.argv[3] == "--file":
            evolver.feed(sys.argv[4], "file")
        else:
            evolver.feed(sys.argv[3], "url")
    elif command == "compile":
        response_file = None
        if "--response" in sys.argv:
            response_file = sys.argv[sys.argv.index("--response") + 1]
        evolver.compile(response_file)
    elif command == "stitch":
        evolver.stitch()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
