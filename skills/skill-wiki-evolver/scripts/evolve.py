#!/usr/bin/env python3
"""
Skill Wiki Evolver - 技能知识库进化引擎

核心流程：
1. Feed: 投喂原始资料到 wiki/raw/
2. Compile: LLM 编译成结构化知识到 wiki/compiled/
3. Stitch: 缝合到 SKILL.md
4. Health Check: 检查知识库健康度
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
import re

class SkillWikiEvolver:
    def __init__(self, skill_name):
        self.skill_name = skill_name
        
        # 查找技能路径
        self.skill_path = self._find_skill_path(skill_name)
        if not self.skill_path:
            raise ValueError(f"找不到技能: {skill_name}")
        
        # 初始化 wiki 目录结构
        self.wiki_path = self.skill_path / "wiki"
        self.raw_path = self.wiki_path / "raw"
        self.compiled_path = self.wiki_path / "compiled"
        self.index_path = self.wiki_path / "index.md"
        
        # 确保目录存在
        for path in [self.raw_path, self.compiled_path]:
            path.mkdir(parents=True, exist_ok=True)
        
        # 创建子分类目录
        for category in ['concepts', 'patterns', 'anti-patterns', 'best-practices']:
            (self.compiled_path / category).mkdir(exist_ok=True)
    
    def _find_skill_path(self, skill_name):
        """查找技能路径（支持模糊匹配）"""
        skills_dir = Path.home() / ".openclaw" / "skills"
        
        # 精确匹配
        exact_path = skills_dir / skill_name
        if exact_path.exists():
            return exact_path
        
        # 模糊匹配
        for skill_dir in skills_dir.iterdir():
            if skill_dir.is_dir() and skill_name.lower() in skill_dir.name.lower():
                return skill_dir
        
        return None
    
    def feed(self, content, source_url=None):
        """投喂原始资料"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"note-{timestamp}.md"
        
        # 添加元数据
        metadata = f"---\nsource: {source_url or 'manual'}\nfed_at: {datetime.now().isoformat()}\n---\n\n"
        
        # 保存到 raw/
        raw_file = self.raw_path / filename
        with open(raw_file, 'w', encoding='utf-8') as f:
            f.write(metadata + content)
        
        print(f"✅ 已投喂到: {raw_file}")
        
        # 记录到共享日志
        self._log_to_shared(f"feed: {self.skill_name} ({source_url or 'manual'})")
        
        return raw_file
    
    def compile(self, llm_response_file=None):
        """LLM 编译知识
        
        Args:
            llm_response_file: LLM 响应文件路径（用于继续编译单个文件）
        """
        print(f"🔄 开始编译 {self.skill_name} 的知识库...")
        
        # 读取所有 raw/ 中的新内容
        raw_files = list(self.raw_path.glob("*.md"))
        if not raw_files:
            print("⚠️ 没有新的原始资料需要编译")
            return
        
        # 读取当前 SKILL.md 摘要
        skill_md_path = self.skill_path / "SKILL.md"
        skill_summary = self._extract_skill_summary(skill_md_path)
        
        # 如果提供了响应文件，只处理对应的原始文件
        if llm_response_file:
            # 从响应文件名提取时间戳
            import re
            match = re.search(r'_(\d+)\.json$', llm_response_file)
            if not match:
                print("❌ 无法从响应文件名提取时间戳")
                return
            
            timestamp = match.group(1)
            request_file = llm_response_file.replace('_response_', '_request_')
            
            # 读取请求文件，找到对应的原始文件
            # （简化：假设请求文件包含原始文件名）
            # 实际上我们可以直接处理第一个未编译的文件
            
            # 加载响应
            compiled_data = self._load_llm_response(llm_response_file)
            
            # 找到第一个未编译的文件
            for raw_file in raw_files:
                # 检查是否已编译（compiled/ 下有对应的文件）
                if self._is_compiled(raw_file):
                    continue
                
                print(f"  处理: {raw_file.name}")
                
                # 保存编译结果
                self._save_compiled(compiled_data, raw_file.stem)
                
                # 删除临时文件
                Path(llm_response_file).unlink(missing_ok=True)
                Path(request_file).unlink(missing_ok=True)
                
                # 标记为已编译
                self._mark_compiled(raw_file)
                
                break
            
            # 检查是否还有未编译的文件
            remaining = [f for f in raw_files if not self._is_compiled(f)]
            if remaining:
                print(f"\n⚠️ 还有 {len(remaining)} 个文件待编译")
                # 为下一个文件生成请求
                next_file = remaining[0]
                print(f"  下一个: {next_file.name}")
                with open(next_file, 'r', encoding='utf-8') as f:
                    raw_content = f.read()
                request_file = self._llm_compile(raw_content, skill_summary, next_file.stem)
                if request_file:
                    print(f"\n⏸️  等待 LLM 编译...")
                    print(f"请主会话读取 {request_file}，完成推理后调用：")
                    print(f"  evolve.py {self.skill_name} --compile-continue <response_file>")
                    return
        else:
            # 正常模式：为第一个未编译的文件生成请求
            for raw_file in raw_files:
                if self._is_compiled(raw_file):
                    continue
                
                print(f"  处理: {raw_file.name}")
                with open(raw_file, 'r', encoding='utf-8') as f:
                    raw_content = f.read()
                
                request_file = self._llm_compile(raw_content, skill_summary, raw_file.stem)
                if request_file:
                    # LLM 请求已发出，等待主会话处理
                    print(f"\n⏸️  等待 LLM 编译...")
                    print(f"请主会话读取 {request_file}，完成推理后调用：")
                    print(f"  evolve.py {self.skill_name} --compile-continue <response_file>")
                    return
        
        # 更新索引
        self._update_index()
        
        print(f"✅ 编译完成")
        
        # 记录到共享日志
        self._log_to_shared(f"compile: {self.skill_name} ({len(raw_files)} files)")
    
    def _llm_compile(self, raw_content, skill_summary, file_stem):
        """请求 LLM 编译知识（通过文件交互）"""
        import time
        timestamp = int(time.time())
        
        # 准备 LLM prompt
        prompt = f"""你是一个技能知识库编译器。

任务：从以下原始资料中提炼结构化知识。

原始资料：
{raw_content[:3000]}

当前技能：{self.skill_name}
当前 SKILL.md 摘要：
{skill_summary[:500]}

请提炼：
1. 核心概念（Concepts）：定义、用途、关联
2. 设计模式（Patterns）：成功案例、适用场景
3. 反模式（Anti-Patterns）：失败案例、避坑指南
4. 最佳实践（Best Practices）：经验总结、推荐做法

输出格式：JSON（必须是合法的JSON，不要有多余的文字）
{{
  "concepts": [
    {{"name": "概念名", "definition": "定义", "usage": "用途", "related": ["相关概念"]}}
  ],
  "patterns": [
    {{"name": "模式名", "description": "描述", "example": "示例", "when_to_use": "适用场景"}}
  ],
  "anti_patterns": [
    {{"name": "反模式名", "problem": "问题", "solution": "解决方案", "example": "示例"}}
  ],
  "best_practices": [
    {{"name": "实践名", "description": "描述", "rationale": "原理", "example": "示例"}}
  ]
}}
"""
        
        # 写 prompt 到临时文件
        request_file = f"/tmp/llm_compile_request_{timestamp}.txt"
        response_file = f"/tmp/llm_compile_response_{timestamp}.json"
        
        with open(request_file, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        print(f"\n{'='*60}")
        print(f"[LLM 编译请求]")
        print(f"请求文件: {request_file}")
        print(f"响应文件: {response_file}")
        print(f"{'='*60}\n")
        
        # 返回 request_file 表示需要主会话处理
        return request_file
    
    def _load_llm_response(self, response_file):
        """加载 LLM 响应"""
        with open(response_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _is_compiled(self, raw_file):
        """检查原始文件是否已编译"""
        # 检查是否有 .compiled 标记文件
        marker_file = raw_file.with_suffix('.compiled')
        return marker_file.exists()
    
    def _mark_compiled(self, raw_file):
        """标记原始文件为已编译"""
        marker_file = raw_file.with_suffix('.compiled')
        marker_file.touch()
    
    def _extract_skill_summary(self, skill_md_path):
        """提取 SKILL.md 的核心摘要"""
        if not skill_md_path.exists():
            return "（新技能，暂无摘要）"
        
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取前 500 字符作为摘要
        lines = content.split('\n')
        summary_lines = []
        for line in lines[:20]:  # 只看前 20 行
            if line.strip() and not line.startswith('#'):
                summary_lines.append(line)
        
        return '\n'.join(summary_lines[:5])  # 最多 5 行
    
    def _save_compiled(self, compiled_data, source_stem):
        """保存编译结果"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        
        # 目录名映射（JSON key -> 实际目录名）
        category_map = {
            'concepts': 'concepts',
            'patterns': 'patterns',
            'anti_patterns': 'anti-patterns',
            'best_practices': 'best-practices'
        }
        
        # 保存到各个分类目录
        for category, items in compiled_data.items():
            if not items:
                continue
            
            # 转换目录名
            dir_name = category_map.get(category, category)
            category_dir = self.compiled_path / dir_name
            
            for item in items:
                name = item.get('name', 'unnamed')
                # 清理文件名
                safe_name = re.sub(r'[^\w\s-]', '', name).strip().replace(' ', '-')
                filename = f"{safe_name}-{timestamp}.md"
                
                # 生成 Markdown 内容
                md_content = self._item_to_markdown(item, category)
                
                # 保存
                file_path = category_dir / filename
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(md_content)
                
                print(f"  ✅ {dir_name}/{filename}")
    
    def _item_to_markdown(self, item, category):
        """将知识项转换为 Markdown"""
        name = item.get('name', 'Unnamed')
        
        md = f"# {name}\n\n"
        md += f"**分类**: {category}\n\n"
        
        # 根据分类添加不同字段
        if category == 'concepts':
            md += f"**定义**: {item.get('definition', 'N/A')}\n\n"
            md += f"**用途**: {item.get('usage', 'N/A')}\n\n"
            if item.get('related'):
                md += f"**相关概念**: {', '.join(item['related'])}\n\n"
        
        elif category == 'patterns':
            md += f"**描述**: {item.get('description', 'N/A')}\n\n"
            md += f"**适用场景**: {item.get('when_to_use', 'N/A')}\n\n"
            md += f"**示例**:\n```\n{item.get('example', 'N/A')}\n```\n\n"
        
        elif category == 'anti-patterns':
            md += f"**问题**: {item.get('problem', 'N/A')}\n\n"
            md += f"**解决方案**: {item.get('solution', 'N/A')}\n\n"
            md += f"**示例**:\n```\n{item.get('example', 'N/A')}\n```\n\n"
        
        elif category == 'best-practices':
            md += f"**描述**: {item.get('description', 'N/A')}\n\n"
            md += f"**原理**: {item.get('rationale', 'N/A')}\n\n"
            md += f"**示例**:\n```\n{item.get('example', 'N/A')}\n```\n\n"
        
        return md
    
    def _update_index(self):
        """更新知识图谱索引"""
        index_content = f"# {self.skill_name} 知识图谱\n\n"
        index_content += f"最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # 遍历各个分类
        for category in ['concepts', 'patterns', 'anti-patterns', 'best-practices']:
            category_dir = self.compiled_path / category
            if not category_dir.exists():
                continue
            
            files = sorted(category_dir.glob("*.md"))
            if not files:
                continue
            
            index_content += f"## {category.title()}\n\n"
            for file in files:
                # 提取标题
                with open(file, 'r', encoding='utf-8') as f:
                    first_line = f.readline().strip()
                    title = first_line.replace('#', '').strip()
                
                index_content += f"- [{title}](compiled/{category}/{file.name})\n"
            
            index_content += "\n"
        
        # 保存索引
        with open(self.index_path, 'w', encoding='utf-8') as f:
            f.write(index_content)
        
        print(f"  ✅ 更新索引: {self.index_path}")
    
    def stitch(self):
        """缝合知识到 SKILL.md"""
        print(f"🧵 开始缝合 {self.skill_name} 的知识...")
        
        skill_md_path = self.skill_path / "SKILL.md"
        
        # 读取当前 SKILL.md
        if skill_md_path.exists():
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            content = f"# {self.skill_name}\n\n"
        
        # 检查是否已有 Wiki 章节
        wiki_section = "\n\n---\n\n## 延伸阅读：Wiki 知识库\n\n"
        wiki_section += f"本技能配备了持续进化的知识库，详见 [wiki/index.md](wiki/index.md)。\n\n"
        wiki_section += "**核心内容**：\n"
        
        # 添加各分类的链接
        for category in ['concepts', 'patterns', 'anti-patterns', 'best-practices']:
            category_dir = self.compiled_path / category
            if category_dir.exists():
                files = list(category_dir.glob("*.md"))
                if files:
                    wiki_section += f"- [{category.title()}](wiki/compiled/{category}/): {len(files)} 条\n"
        
        # 如果已有 Wiki 章节，替换；否则追加
        wiki_marker = "## 延伸阅读：Wiki 知识库"
        if wiki_marker in content:
            # 找到章节起始位置（可能前面有分隔符）
            start_idx = content.find(wiki_marker)
            
            # 向前查找是否有分隔符（最多回溯 20 个字符）
            search_start = max(0, start_idx - 20)
            prefix = content[search_start:start_idx]
            
            # 如果前面有 ---，从分隔符开始替换
            if '---' in prefix:
                separator_idx = content.rfind('---', search_start, start_idx)
                start_idx = separator_idx
            
            # 找到下一个二级标题或文件末尾
            next_section = content.find("\n## ", start_idx + len(wiki_marker))
            if next_section == -1:
                # 没有下一个章节，替换到文件末尾
                content = content[:start_idx] + wiki_section
            else:
                # 有下一个章节，替换到下一个章节前
                content = content[:start_idx] + wiki_section + "\n" + content[next_section+1:]
        else:
            # 追加新章节
            content += wiki_section
        
        # 保存
        with open(skill_md_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 缝合完成: {skill_md_path}")
        
        # 记录到共享日志
        self._log_to_shared(f"stitch: {self.skill_name}")
    
    def health_check(self):
        """检查知识库健康度"""
        print(f"🏥 检查 {self.skill_name} 知识库健康度...")
        
        issues = []
        
        # 检查目录结构
        if not self.wiki_path.exists():
            issues.append("❌ wiki/ 目录不存在")
        
        if not self.raw_path.exists():
            issues.append("❌ wiki/raw/ 目录不存在")
        
        if not self.compiled_path.exists():
            issues.append("❌ wiki/compiled/ 目录不存在")
        
        # 检查索引
        if not self.index_path.exists():
            issues.append("⚠️ wiki/index.md 不存在")
        
        # 检查内容
        raw_count = len(list(self.raw_path.glob("*.md"))) if self.raw_path.exists() else 0
        compiled_count = sum(
            len(list((self.compiled_path / cat).glob("*.md")))
            for cat in ['concepts', 'patterns', 'anti-patterns', 'best-practices']
            if (self.compiled_path / cat).exists()
        )
        
        print(f"\n📊 统计:")
        print(f"  原始资料: {raw_count} 篇")
        print(f"  编译知识: {compiled_count} 条")
        
        if issues:
            print(f"\n⚠️ 发现 {len(issues)} 个问题:")
            for issue in issues:
                print(f"  {issue}")
        else:
            print(f"\n✅ 知识库健康")
        
        return len(issues) == 0
    
    def _log_to_shared(self, message):
        """记录到共享日志"""
        log_file = Path.home() / ".openclaw" / "shared-memory" / "skill-wiki-evolution.log"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")

def main():
    parser = argparse.ArgumentParser(description="Skill Wiki Evolver")
    parser.add_argument('skill_name', help='技能名称（支持模糊匹配）')
    parser.add_argument('--feed', type=str, help='投喂内容（文件路径或 URL）')
    parser.add_argument('--compile', action='store_true', help='编译知识')
    parser.add_argument('--compile-continue', type=str, help='继续编译（提供 LLM 响应文件）')
    parser.add_argument('--stitch', action='store_true', help='缝合到 SKILL.md')
    parser.add_argument('--health-check', action='store_true', help='健康检查')
    parser.add_argument('--auto', action='store_true', help='自动执行 feed + compile + stitch')
    
    args = parser.parse_args()
    
    try:
        evolver = SkillWikiEvolver(args.skill_name)
        
        if args.feed:
            # 读取内容
            if args.feed.startswith('http'):
                # TODO: 支持 URL
                print("❌ 暂不支持 URL，请先下载内容")
                sys.exit(1)
            else:
                # 读取文件
                with open(args.feed, 'r', encoding='utf-8') as f:
                    content = f.read()
                evolver.feed(content, source_url=args.feed)
        
        if args.compile or args.compile_continue:
            evolver.compile(llm_response_file=args.compile_continue)
        
        if args.stitch:
            evolver.stitch()
        
        if args.health_check:
            evolver.health_check()
        
        if args.auto:
            # 自动流程
            if args.feed:
                evolver.compile()
                evolver.stitch()
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
