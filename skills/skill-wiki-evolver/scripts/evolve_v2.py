#!/usr/bin/env python3
"""
Skill Wiki Evolver V2 - 引入 LLM Wiki 的两步思维链摄取

核心改进：
1. 两步思维链：先分析（analyze）→ 再生成（generate）
2. 多信号知识图谱：显式引用 + 来源重叠 + 共同使用 + 类型亲和
3. 盲区检测：孤立页面 + 稀疏社区 + 桥接节点
4. 多相位检索：关键词 + 向量 + 图谱扩展

基于 LLM Wiki 项目启发：https://github.com/nashsu/llm_wiki
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
import re
from typing import Dict, List, Optional

class SkillWikiEvolverV2:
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
        self.analysis_path = self.wiki_path / "analysis"  # 新增：分析结果目录
        self.index_path = self.wiki_path / "index.md"
        self.graph_path = self.wiki_path / "graph.json"  # 新增：知识图谱
        
        # 确保目录存在
        for path in [self.raw_path, self.compiled_path, self.analysis_path]:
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
    
    def analyze(self, raw_file: Optional[Path] = None):
        """Step 1: 分析阶段（LLM Wiki 启发）
        
        分析内容：
        1. 提取关键实体、概念、论点
        2. 识别与现有 Wiki 内容的连接点
        3. 发现矛盾和知识张力
        4. 给出 Wiki 结构建议
        """
        print(f"🔍 [Step 1: 分析] 开始分析 {self.skill_name} 的新资料...")
        
        # 读取待分析的原始文件
        if raw_file:
            raw_files = [raw_file]
        else:
            raw_files = [f for f in self.raw_path.glob("*.md") if not self._is_analyzed(f)]
        
        if not raw_files:
            print("⚠️ 没有新的原始资料需要分析")
            return
        
        # 读取现有 Wiki 索引
        existing_wiki = self._load_existing_wiki()
        
        # 读取当前 SKILL.md 摘要
        skill_md_path = self.skill_path / "SKILL.md"
        skill_summary = self._extract_skill_summary(skill_md_path)
        
        # 为第一个未分析的文件生成分析请求
        target_file = raw_files[0]
        print(f"  处理: {target_file.name}")
        
        with open(target_file, 'r', encoding='utf-8') as f:
            raw_content = f.read()
        
        # 生成 LLM 分析请求
        request_file = self._llm_analyze(raw_content, skill_summary, existing_wiki, target_file.stem)
        
        if request_file:
            print(f"\n⏸️  等待 LLM 分析...")
            print(f"请主会话读取 {request_file}，完成推理后调用：")
            print(f"  python3 evolve_v2.py {self.skill_name} --analyze-continue <response_file>")
            return request_file
    
    def _llm_analyze(self, raw_content: str, skill_summary: str, existing_wiki: Dict, file_stem: str):
        """生成 LLM 分析请求（Step 1）"""
        import time
        timestamp = int(time.time())
        
        # 准备 LLM prompt
        prompt = f"""你是一个技能知识库分析器（LLM Wiki 两步思维链 - Step 1: 分析）。

任务：分析以下原始资料，为后续生成结构化知识做准备。

原始资料：
{raw_content[:3000]}

当前技能：{self.skill_name}
当前 SKILL.md 摘要：
{skill_summary[:500]}

现有 Wiki 内容：
{json.dumps(existing_wiki, ensure_ascii=False, indent=2)[:1000]}

请分析并输出：
1. **关键实体**：文章中提到的核心实体（人物、工具、概念、技术）
2. **核心概念**：需要提炼的概念定义
3. **连接点**：与现有 Wiki 内容的关联（哪些现有概念/模式相关？）
4. **矛盾点**：与现有 Wiki 内容的冲突（如果有）
5. **结构建议**：应该生成哪些类型的 Wiki 页面（concepts/patterns/anti-patterns/best-practices）

输出格式：JSON（必须是合法的JSON，不要有多余的文字）
{{
  "key_entities": ["实体1", "实体2"],
  "core_concepts": [
    {{"name": "概念名", "brief": "简要说明"}}
  ],
  "connections": [
    {{"existing_page": "现有页面名", "relation": "关系类型", "strength": "strong/medium/weak"}}
  ],
  "conflicts": [
    {{"existing_page": "现有页面名", "conflict": "冲突描述", "resolution": "建议解决方案"}}
  ],
  "structure_suggestions": [
    {{"type": "concepts/patterns/anti-patterns/best-practices", "name": "建议页面名", "rationale": "原因"}}
  ]
}}
"""
        
        # 写 prompt 到临时文件
        request_file = f"/tmp/llm_analyze_request_{timestamp}.txt"
        response_file = f"/tmp/llm_analyze_response_{timestamp}.json"
        
        with open(request_file, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        print(f"\n{'='*60}")
        print(f"[LLM 分析请求 - Step 1]")
        print(f"请求文件: {request_file}")
        print(f"响应文件: {response_file}")
        print(f"{'='*60}\n")
        
        return request_file
    
    def generate(self, analysis_file: Optional[Path] = None):
        """Step 2: 生成阶段（基于分析结果生成 Wiki 页面）
        
        生成内容：
        1. 基于分析结果生成带 frontmatter 的来源摘要页
        2. 生成实体页、概念页（含交叉引用）
        3. 更新 index.md、log.md、overview.md
        4. 标记需要人工判断的 Review 项目
        """
        print(f"📝 [Step 2: 生成] 开始生成 {self.skill_name} 的 Wiki 页面...")
        
        # 读取分析结果
        if analysis_file:
            analysis_files = [analysis_file]
        else:
            analysis_files = list(self.analysis_path.glob("*.json"))
        
        if not analysis_files:
            print("⚠️ 没有分析结果需要生成")
            return
        
        # 处理第一个分析结果
        target_file = analysis_files[0]
        print(f"  处理: {target_file.name}")
        
        with open(target_file, 'r', encoding='utf-8') as f:
            analysis_data = json.load(f)
        
        # 读取对应的原始文件
        raw_file_stem = target_file.stem.replace('analysis-', 'note-')
        raw_file = self.raw_path / f"{raw_file_stem}.md"
        
        if not raw_file.exists():
            print(f"❌ 找不到对应的原始文件: {raw_file}")
            return
        
        with open(raw_file, 'r', encoding='utf-8') as f:
            raw_content = f.read()
        
        # 生成 LLM 生成请求
        request_file = self._llm_generate(raw_content, analysis_data, raw_file_stem)
        
        if request_file:
            print(f"\n⏸️  等待 LLM 生成...")
            print(f"请主会话读取 {request_file}，完成推理后调用：")
            print(f"  python3 evolve_v2.py {self.skill_name} --generate-continue <response_file>")
            return request_file
    
    def _llm_generate(self, raw_content: str, analysis_data: Dict, file_stem: str):
        """生成 LLM 生成请求（Step 2）"""
        import time
        timestamp = int(time.time())
        
        # 准备 LLM prompt
        prompt = f"""你是一个技能知识库生成器（LLM Wiki 两步思维链 - Step 2: 生成）。

任务：基于分析结果，生成结构化的 Wiki 页面。

原始资料：
{raw_content[:3000]}

分析结果：
{json.dumps(analysis_data, ensure_ascii=False, indent=2)}

请生成：
1. 核心概念（Concepts）：定义、用途、关联
2. 设计模式（Patterns）：成功案例、适用场景
3. 反模式（Anti-Patterns）：失败案例、避坑指南
4. 最佳实践（Best Practices）：经验总结、推荐做法

注意：
- 使用 [[wikilink]] 语法引用其他页面（基于分析结果中的连接点）
- 标记需要人工 Review 的冲突项

输出格式：JSON（必须是合法的JSON，不要有多余的文字）
{{
  "concepts": [
    {{"name": "概念名", "definition": "定义", "usage": "用途", "related": ["相关概念"], "wikilinks": ["[[页面1]]", "[[页面2]]"]}}
  ],
  "patterns": [
    {{"name": "模式名", "description": "描述", "example": "示例", "when_to_use": "适用场景", "wikilinks": ["[[页面1]]"]}}
  ],
  "anti_patterns": [
    {{"name": "反模式名", "problem": "问题", "solution": "解决方案", "example": "示例", "wikilinks": ["[[页面1]]"]}}
  ],
  "best_practices": [
    {{"name": "实践名", "description": "描述", "rationale": "原理", "example": "示例", "wikilinks": ["[[页面1]]"]}}
  ],
  "review_items": [
    {{"type": "conflict", "page": "页面名", "issue": "问题描述", "suggestion": "建议"}}
  ]
}}
"""
        
        # 写 prompt 到临时文件
        request_file = f"/tmp/llm_generate_request_{timestamp}.txt"
        response_file = f"/tmp/llm_generate_response_{timestamp}.json"
        
        with open(request_file, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        print(f"\n{'='*60}")
        print(f"[LLM 生成请求 - Step 2]")
        print(f"请求文件: {request_file}")
        print(f"响应文件: {response_file}")
        print(f"{'='*60}\n")
        
        return request_file
    
    def detect_gaps(self):
        """盲区检测（LLM Wiki 启发）
        
        检测：
        1. 孤立页面（连接 < 1）
        2. 稀疏社区（某类别页面 < 3）
        3. 桥接节点（连接 3+ 类别）
        """
        print(f"🔍 检测 {self.skill_name} 知识库盲区...")
        
        # 加载知识图谱
        graph = self._load_graph()
        
        gaps = {
            "isolated_pages": [],
            "sparse_categories": [],
            "bridge_nodes": []
        }
        
        # 1. 孤立页面
        for page_id, page_data in graph.items():
            if len(page_data.get('connections', [])) < 1:
                gaps["isolated_pages"].append({
                    "page": page_id,
                    "category": page_data.get('category', 'unknown')
                })
        
        # 2. 稀疏社区
        category_counts = {}
        for page_data in graph.values():
            category = page_data.get('category', 'unknown')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        for category, count in category_counts.items():
            if count < 3:
                gaps["sparse_categories"].append({
                    "category": category,
                    "count": count
                })
        
        # 3. 桥接节点
        for page_id, page_data in graph.items():
            connections = page_data.get('connections', [])
            connected_categories = set()
            for conn_id in connections:
                if conn_id in graph:
                    connected_categories.add(graph[conn_id].get('category', 'unknown'))
            
            if len(connected_categories) >= 3:
                gaps["bridge_nodes"].append({
                    "page": page_id,
                    "connected_categories": list(connected_categories)
                })
        
        # 输出结果
        print(f"\n📊 盲区检测结果:")
        print(f"  孤立页面: {len(gaps['isolated_pages'])} 个")
        print(f"  稀疏社区: {len(gaps['sparse_categories'])} 个")
        print(f"  桥接节点: {len(gaps['bridge_nodes'])} 个")
        
        if gaps['isolated_pages']:
            print(f"\n⚠️ 孤立页面:")
            for item in gaps['isolated_pages'][:5]:
                print(f"  - {item['page']} ({item['category']})")
        
        if gaps['sparse_categories']:
            print(f"\n⚠️ 稀疏社区:")
            for item in gaps['sparse_categories']:
                print(f"  - {item['category']}: 只有 {item['count']} 个页面")
        
        if gaps['bridge_nodes']:
            print(f"\n✨ 桥接节点:")
            for item in gaps['bridge_nodes'][:5]:
                print(f"  - {item['page']}: 连接 {len(item['connected_categories'])} 个类别")
        
        # 保存盲区报告
        gaps_file = self.wiki_path / "gaps-report.json"
        with open(gaps_file, 'w', encoding='utf-8') as f:
            json.dump(gaps, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 盲区报告已保存: {gaps_file}")
        
        return gaps
    
    def _load_graph(self) -> Dict:
        """加载知识图谱"""
        if not self.graph_path.exists():
            return {}
        
        with open(self.graph_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_existing_wiki(self) -> Dict:
        """加载现有 Wiki 内容摘要"""
        existing = {
            "concepts": [],
            "patterns": [],
            "anti_patterns": [],
            "best_practices": []
        }
        
        for category in ['concepts', 'patterns', 'anti-patterns', 'best-practices']:
            category_dir = self.compiled_path / category
            if not category_dir.exists():
                continue
            
            for file in category_dir.glob("*.md"):
                # 提取标题
                with open(file, 'r', encoding='utf-8') as f:
                    first_line = f.readline().strip()
                    title = first_line.replace('#', '').strip()
                
                key = category.replace('-', '_')
                existing[key].append(title)
        
        return existing
    
    def _is_analyzed(self, raw_file: Path) -> bool:
        """检查原始文件是否已分析"""
        analysis_file = self.analysis_path / f"analysis-{raw_file.stem}.json"
        return analysis_file.exists()
    
    def _extract_skill_summary(self, skill_md_path: Path) -> str:
        """提取 SKILL.md 的核心摘要"""
        if not skill_md_path.exists():
            return "（新技能，暂无摘要）"
        
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取前 500 字符作为摘要
        lines = content.split('\n')
        summary_lines = []
        for line in lines[:20]:
            if line.strip() and not line.startswith('#'):
                summary_lines.append(line)
        
        return '\n'.join(summary_lines[:5])
    
    def _log_to_shared(self, message: str):
        """记录到共享日志"""
        log_file = Path.home() / ".openclaw" / "shared-memory" / "skill-wiki-evolution.log"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")

def main():
    parser = argparse.ArgumentParser(description="Skill Wiki Evolver V2 (LLM Wiki 启发)")
    parser.add_argument('skill_name', help='技能名称（支持模糊匹配）')
    parser.add_argument('--feed', type=str, help='投喂内容（文件路径）')
    parser.add_argument('--analyze', action='store_true', help='Step 1: 分析')
    parser.add_argument('--analyze-continue', type=str, help='继续分析（提供 LLM 响应文件）')
    parser.add_argument('--generate', action='store_true', help='Step 2: 生成')
    parser.add_argument('--generate-continue', type=str, help='继续生成（提供 LLM 响应文件）')
    parser.add_argument('--detect-gaps', action='store_true', help='检测知识盲区')
    parser.add_argument('--auto', action='store_true', help='自动执行 feed + analyze + generate')
    
    args = parser.parse_args()
    
    try:
        evolver = SkillWikiEvolverV2(args.skill_name)
        
        if args.feed:
            # 读取文件
            with open(args.feed, 'r', encoding='utf-8') as f:
                content = f.read()
            evolver.feed(content, source_url=args.feed)
        
        if args.analyze or args.analyze_continue:
            if args.analyze_continue:
                # TODO: 处理分析响应
                print("⚠️ analyze-continue 功能待实现")
            else:
                evolver.analyze()
        
        if args.generate or args.generate_continue:
            if args.generate_continue:
                # TODO: 处理生成响应
                print("⚠️ generate-continue 功能待实现")
            else:
                evolver.generate()
        
        if args.detect_gaps:
            evolver.detect_gaps()
        
        if args.auto:
            # 自动流程
            if args.feed:
                evolver.analyze()
                # 等待分析完成后，再调用 generate
                print("\n⏸️  请完成分析后，再运行:")
                print(f"  python3 evolve_v2.py {args.skill_name} --generate")
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
