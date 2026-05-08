#!/usr/bin/env python3
"""
技能进化引擎
基于 Karpathy 的个人知识库方案改造

使用方法：
  ./evolve.py <skill-name> --feed --url <url>          # 投喂网页文章
  ./evolve.py <skill-name> --feed --file <file>        # 投喂本地文件
  ./evolve.py <skill-name> --feed --text <text>        # 投喂文本内容
  ./evolve.py <skill-name> --compile                   # LLM 编译知识（生成请求）
  ./evolve.py <skill-name> --compile-continue <json>   # 继续编译（处理响应）
  ./evolve.py <skill-name> --stitch                    # 缝合到 SKILL.md
  ./evolve.py <skill-name> --health-check              # 健康检查
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
import hashlib

class SkillEvolver:
    def __init__(self, skill_name):
        self.skill_name = skill_name
        self.skills_root = Path("/root/openclaw/skills")
        self.skill_path = self.skills_root / skill_name
        self.wiki_path = self.skill_path / "wiki"
        self.raw_path = self.wiki_path / "raw"
        self.compiled_path = self.wiki_path / "compiled"
        self.skill_md = self.skill_path / "SKILL.md"
        self.index_md = self.wiki_path / "index.md"
        self.compiled_files = self.wiki_path / ".compiled_files"
        
        # 确保目录存在
        self.raw_path.mkdir(parents=True, exist_ok=True)
        (self.compiled_path / "concepts").mkdir(parents=True, exist_ok=True)
        (self.compiled_path / "patterns").mkdir(parents=True, exist_ok=True)
        (self.compiled_path / "anti-patterns").mkdir(parents=True, exist_ok=True)
        (self.compiled_path / "best-practices").mkdir(parents=True, exist_ok=True)
    
    def feed(self, source, content_type="text", content=None):
        """投喂知识到 wiki/raw/"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if content_type == "url":
            # 使用 wechat-reader 或其他工具获取内容
            print(f"请使用 wechat-reader 或其他工具先获取内容，然后用 --text 投喂")
            return None
        elif content_type == "file":
            source_path = Path(source)
            if not source_path.exists():
                print(f"文件不存在: {source}")
                return None
            content = source_path.read_text()
            filename = f"{timestamp}_{source_path.stem}.md"
        elif content_type == "text":
            content = source
            # 生成内容哈希作为文件名
            content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
            filename = f"{timestamp}_{content_hash}.md"
        else:
            print(f"不支持的内容类型: {content_type}")
            return None
        
        # 保存到 wiki/raw/
        raw_file = self.raw_path / filename
        raw_file.write_text(f"# 投喂时间: {timestamp}\n\n{content}")
        print(f"知识已投喂到: {raw_file}")
        return raw_file
    
    def compile(self):
        """生成 LLM 编译请求"""
        # 读取未编译的文件
        compiled_set = set()
        if self.compiled_files.exists():
            compiled_set = set(self.compiled_files.read_text().strip().split("\n"))
        
        raw_files = list(self.raw_path.glob("*.md"))
        uncompiled = [f for f in raw_files if f.name not in compiled_set]
        
        if not uncompiled:
            print("没有需要编译的新内容")
            return
        
        # 读取 SKILL.md 摘要
        skill_summary = ""
        if self.skill_md.exists():
            lines = self.skill_md.read_text().split("\n")
            skill_summary = "\n".join(lines[:50])  # 前50行作为摘要
        
        # 生成 LLM 编译请求
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        request_file = Path(f"/tmp/llm_compile_request_{timestamp}.txt")
        
        request_content = f"""你是一个技能知识库编译器。

任务：从以下原始资料中提炼结构化知识。

当前技能：{self.skill_name}
当前 SKILL.md 摘要：
{skill_summary}

原始资料：
"""
        
        for raw_file in uncompiled:
            request_content += f"\n--- {raw_file.name} ---\n"
            request_content += raw_file.read_text()
            request_content += "\n\n"
        
        request_content += """\n请提炼：
1. 核心概念（Concepts）：定义、用途、关联
2. 设计模式（Patterns）：成功案例、适用场景
3. 反模式（Anti-Patterns）：失败案例、避坑指南
4. 最佳实践（Best Practices）：经验总结、推荐做法

要求：
- 提取的知识必须是**领域特定**的，与当前技能直接相关
- 避免提取通用的元知识（如"持续投喂""知识积累"）
- 每个词条包含：标题、描述、示例、关联词条

输出格式：JSON
{
  "concepts": [
    {"title": "概念名", "description": "定义", "example": "示例", "related": ["相关词条"]}
  ],
  "patterns": [
    {"title": "模式名", "description": "说明", "scenario": "适用场景", "example": "示例"}
  ],
  "anti_patterns": [
    {"title": "反模式名", "description": "问题", "why_bad": "为什么不好", "solution": "解决方案"}
  ],
  "best_practices": [
    {"title": "实践名", "description": "说明", "why": "为什么这样做", "example": "示例"}
  ]
}

请将 JSON 结果保存到: /tmp/llm_compile_response_{timestamp}.json
然后调用: ./evolve.py {self.skill_name} --compile-continue /tmp/llm_compile_response_{timestamp}.json
"""
        
        request_file.write_text(request_content)
        print(f"LLM 编译请求已保存到: {request_file}")
        print(f"\n请主会话 LLM 读取此文件，完成推理，并将结果保存到:")
        print(f"/tmp/llm_compile_response_{timestamp}.json")
        print(f"\n然后调用:")
        print(f"./evolve.py {self.skill_name} --compile-continue /tmp/llm_compile_response_{timestamp}.json")
        
        # 返回特殊状态码，表示需要 LLM 介入
        sys.exit(42)
    
    def compile_continue(self, response_file):
        """处理 LLM 编译响应"""
        response_path = Path(response_file)
        if not response_path.exists():
            print(f"响应文件不存在: {response_file}")
            return
        
        # 读取 LLM 响应
        try:
            result = json.loads(response_path.read_text())
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败: {e}")
            return
        
        # 保存编译结果
        stats = {"concepts": 0, "patterns": 0, "anti_patterns": 0, "best_practices": 0}
        
        for concept in result.get("concepts", []):
            filename = self._sanitize_filename(concept["title"]) + ".md"
            filepath = self.compiled_path / "concepts" / filename
            content = f"# {concept['title']}\n\n"
            content += f"**定义**: {concept['description']}\n\n"
            if "example" in concept:
                content += f"**示例**: {concept['example']}\n\n"
            if "related" in concept and concept["related"]:
                content += f"**相关词条**: {', '.join(concept['related'])}\n"
            filepath.write_text(content)
            stats["concepts"] += 1
        
        for pattern in result.get("patterns", []):
            filename = self._sanitize_filename(pattern["title"]) + ".md"
            filepath = self.compiled_path / "patterns" / filename
            content = f"# {pattern['title']}\n\n"
            content += f"**说明**: {pattern['description']}\n\n"
            if "scenario" in pattern:
                content += f"**适用场景**: {pattern['scenario']}\n\n"
            if "example" in pattern:
                content += f"**示例**: {pattern['example']}\n"
            filepath.write_text(content)
            stats["patterns"] += 1
        
        for anti in result.get("anti_patterns", []):
            filename = self._sanitize_filename(anti["title"]) + ".md"
            filepath = self.compiled_path / "anti-patterns" / filename
            content = f"# {anti['title']}\n\n"
            content += f"**问题**: {anti['description']}\n\n"
            if "why_bad" in anti:
                content += f"**为什么不好**: {anti['why_bad']}\n\n"
            if "solution" in anti:
                content += f"**解决方案**: {anti['solution']}\n"
            filepath.write_text(content)
            stats["anti_patterns"] += 1
        
        for practice in result.get("best_practices", []):
            filename = self._sanitize_filename(practice["title"]) + ".md"
            filepath = self.compiled_path / "best-practices" / filename
            content = f"# {practice['title']}\n\n"
            content += f"**说明**: {practice['description']}\n\n"
            if "why" in practice:
                content += f"**为什么这样做**: {practice['why']}\n\n"
            if "example" in practice:
                content += f"**示例**: {practice['example']}\n"
            filepath.write_text(content)
            stats["best_practices"] += 1
        
        # 更新编译状态
        raw_files = list(self.raw_path.glob("*.md"))
        compiled_list = [f.name for f in raw_files]
        self.compiled_files.write_text("\n".join(compiled_list))
        
        # 更新索引
        self._update_index()
        
        print(f"编译完成:")
        print(f"  - 概念: {stats['concepts']} 个")
        print(f"  - 模式: {stats['patterns']} 个")
        print(f"  - 反模式: {stats['anti_patterns']} 个")
        print(f"  - 最佳实践: {stats['best_practices']} 个")
    
    def stitch(self):
        """缝合到 SKILL.md"""
        if not self.skill_md.exists():
            print(f"SKILL.md 不存在: {self.skill_md}")
            return
        
        # 读取现有 SKILL.md
        skill_content = self.skill_md.read_text()
        
        # 收集编译后的知识
        knowledge = {
            "concepts": list((self.compiled_path / "concepts").glob("*.md")),
            "patterns": list((self.compiled_path / "patterns").glob("*.md")),
            "anti_patterns": list((self.compiled_path / "anti-patterns").glob("*.md")),
            "best_practices": list((self.compiled_path / "best-practices").glob("*.md"))
        }
        
        total = sum(len(v) for v in knowledge.values())
        if total == 0:
            print("没有编译后的知识可以缝合")
            return
        
        # 生成延伸阅读章节
        extension = "\n\n## 延伸阅读\n\n"
        extension += "技能知识库持续进化中，以下是编译后的结构化知识：\n\n"
        
        if knowledge["concepts"]:
            extension += "### 核心概念\n\n"
            for f in sorted(knowledge["concepts"]):
                title = f.stem.replace("-", " ").title()
                rel_path = f.relative_to(self.skill_path)
                extension += f"- [{title}]({rel_path})\n"
            extension += "\n"
        
        if knowledge["patterns"]:
            extension += "### 设计模式\n\n"
            for f in sorted(knowledge["patterns"]):
                title = f.stem.replace("-", " ").title()
                rel_path = f.relative_to(self.skill_path)
                extension += f"- [{title}]({rel_path})\n"
            extension += "\n"
        
        if knowledge["anti_patterns"]:
            extension += "### 反模式（避坑指南）\n\n"
            for f in sorted(knowledge["anti_patterns"]):
                title = f.stem.replace("-", " ").title()
                rel_path = f.relative_to(self.skill_path)
                extension += f"- [{title}]({rel_path})\n"
            extension += "\n"
        
        if knowledge["best_practices"]:
            extension += "### 最佳实践\n\n"
            for f in sorted(knowledge["best_practices"]):
                title = f.stem.replace("-", " ").title()
                rel_path = f.relative_to(self.skill_path)
                extension += f"- [{title}]({rel_path})\n"
            extension += "\n"
        
        # 检查是否已有延伸阅读章节
        if "## 延伸阅读" in skill_content:
            # 替换现有章节
            lines = skill_content.split("\n")
            new_lines = []
            skip = False
            for line in lines:
                if line.startswith("## 延伸阅读"):
                    skip = True
                    continue
                if skip and line.startswith("## "):
                    skip = False
                if not skip:
                    new_lines.append(line)
            skill_content = "\n".join(new_lines).rstrip() + extension
        else:
            # 追加新章节
            skill_content = skill_content.rstrip() + extension
        
        # 写回 SKILL.md
        self.skill_md.write_text(skill_content)
        print(f"已将 {total} 条知识缝合到 SKILL.md")
    
    def health_check(self):
        """健康检查"""
        print("健康检查功能开发中...")
        # TODO: 实现健康检查逻辑
    
    def _update_index(self):
        """更新知识图谱索引"""
        index_content = f"# {self.skill_name} 知识图谱\n\n"
        index_content += f"最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        categories = [
            ("concepts", "核心概念"),
            ("patterns", "设计模式"),
            ("anti-patterns", "反模式"),
            ("best-practices", "最佳实践")
        ]
        
        for dirname, title in categories:
            dirpath = self.compiled_path / dirname
            files = sorted(dirpath.glob("*.md"))
            if files:
                index_content += f"## {title}\n\n"
                for f in files:
                    name = f.stem.replace("-", " ").title()
                    rel_path = f.relative_to(self.wiki_path)
                    index_content += f"- [{name}]({rel_path})\n"
                index_content += "\n"
        
        self.index_md.write_text(index_content)
    
    def _sanitize_filename(self, title):
        """清理文件名"""
        return title.lower().replace(" ", "-").replace("/", "-").replace(":", "")

def main():
    parser = argparse.ArgumentParser(description="技能进化引擎")
    parser.add_argument("skill_name", help="技能名称")
    parser.add_argument("--feed", action="store_true", help="投喂知识")
    parser.add_argument("--url", help="投喂 URL")
    parser.add_argument("--file", help="投喂文件")
    parser.add_argument("--text", help="投喂文本")
    parser.add_argument("--compile", action="store_true", help="LLM 编译知识")
    parser.add_argument("--compile-continue", help="继续编译（处理 LLM 响应）")
    parser.add_argument("--stitch", action="store_true", help="缝合到 SKILL.md")
    parser.add_argument("--health-check", action="store_true", help="健康检查")
    
    args = parser.parse_args()
    
    evolver = SkillEvolver(args.skill_name)
    
    if args.feed:
        if args.url:
            evolver.feed(args.url, "url")
        elif args.file:
            evolver.feed(args.file, "file")
        elif args.text:
            evolver.feed(args.text, "text")
        else:
            print("请指定 --url, --file 或 --text")
    elif args.compile:
        evolver.compile()
    elif args.compile_continue:
        evolver.compile_continue(args.compile_continue)
    elif args.stitch:
        evolver.stitch()
    elif args.health_check:
        evolver.health_check()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
