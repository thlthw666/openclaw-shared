#!/usr/bin/env python3
"""
Entity Extraction Pipeline - 实体提取管道

基于 GBrain 的 entity-detection 思想：
1. 扫描对话/文本
2. 检测实体（人名/公司/概念/想法）
3. 写入 Brain 页面

使用方式：
    python3 entity_extraction.py --source "对话内容"
    python3 entity_extraction.py --file /path/to/memory/2026-05-01.md
    python3 entity_extraction.py --dream-cycle  # 执行 Dream Cycle
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass

BRAIN_ROOT = Path('/root/.openclaw/brain')
BRAIN_TYPES = ['people', 'concepts', 'projects', 'companies', 'originals']


@dataclass
class Entity:
    """检测到的实体"""
    name: str
    type: str  # people / concepts / projects / companies / originals
    slug: str
    source: str  # 来源
    timestamp: str
    excerpt: str = ""  # 相关内容片段


class EntityExtractor:
    """实体提取器"""
    
    def __init__(self):
        self.entities: List[Entity] = []
        
    def extract(self, text: str, source: str = "manual") -> List[Entity]:
        """从文本中提取实体"""
        entities = []
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        # 0. 提取已知关键实体（高精度模式）
        entities.extend(self._extract_known_entities(text))
        
        # 1. 提取公司/组织（简单模式）
        companies = self._extract_companies(text)
        for name in companies:
            entities.append(Entity(
                name=name,
                type='companies',
                slug=self._to_slug(name),
                source=source,
                timestamp=timestamp,
                excerpt=self._get_excerpt(text, name)
            ))
        
        # 2. 提取概念（被引用的术语）
        concepts = self._extract_concepts(text)
        for name in concepts:
            entities.append(Entity(
                name=name,
                type='concepts',
                slug=self._to_slug(name),
                source=source,
                timestamp=timestamp,
                excerpt=self._get_excerpt(text, name)
            ))
        
        # 3. 去重 + 过滤
        seen = {}  # name -> True（按 name 去重）
        unique_entities = []
        for e in entities:
            # 过滤：名字太短
            if len(e.name) < 2:
                continue
            # 过滤：包含"的"字
            if '的' in e.name[:3]:
                continue
            # 过滤：常见非实体词
            if e.name in ['项目', '价值', '讨论', '实现', '方法', '团队', '今天', '上周', '下周', '上有开源']:
                continue
            # 过滤：包含常见动词
            if any(v in e.name for v in ['讨论', '研究', '合作', '交流', '沟通', '提出', '表示']):
                continue
            # 去重（按 name 小写去重）
            key = e.name.lower()
            if key not in seen:
                seen[key] = True
                unique_entities.append(e)
        
        return unique_entities
    
    def _extract_chinese_names(self, text: str) -> Set[str]:
        """提取中文人名（基于常见姓名模式）"""
        names = set()
        # 只匹配有明显人名模式的：
        # 1. "和XXX讨论" / "和XXX研究" / "与XXX合作"
        # 2. "XXX说" / "XXX认为" / "XXX指出"
        patterns = [
            r'(?:和|与|同)\s*([\u4e00-\u9fff]{2,3})\s*(?:讨论|研究|合作|交流|沟通)',
            r'([\u4e00-\u9fff]{2,3})(?:说|认为|指出|表示|发现|提出)',
        ]
        for pattern in patterns:
            for match in re.findall(pattern, text):
                if len(match) >= 2:
                    names.add(match)
        return names
    
    def _extract_known_entities(self, text: str) -> List[Entity]:
        """提取已知的关键实体（硬编码模式）"""
        entities = []
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        # 石头哥
        if '石头哥' in text:
            entities.append(Entity(
                name='石头哥',
                type='people',
                slug='shi-tou-ge',
                source='pattern_match',
                timestamp=timestamp,
                excerpt=self._get_excerpt(text, '石头哥')
            ))
        
        # 南怀瑾
        if '南怀瑾' in text:
            entities.append(Entity(
                name='南怀瑾',
                type='people',
                slug='nan-huaijin',
                source='pattern_match',
                timestamp=timestamp,
                excerpt=self._get_excerpt(text, '南怀瑾')
            ))
        
        # OpenClaw
        if 'OpenClaw' in text or 'openclaw' in text.lower():
            entities.append(Entity(
                name='OpenClaw',
                type='projects',
                slug='openclaw',
                source='pattern_match',
                timestamp=timestamp,
                excerpt=self._get_excerpt(text, 'OpenClaw')
            ))
        
        # GitHub
        if 'GitHub' in text or 'GitHub' in text:
            entities.append(Entity(
                name='GitHub',
                type='companies',
                slug='github',
                source='pattern_match',
                timestamp=timestamp,
                excerpt=self._get_excerpt(text, 'GitHub')
            ))
        
        return entities
    
    def _extract_english_names(self, text: str) -> Set[str]:
        """提取英文人名（简化版，避免误识别）"""
        # 暂时禁用英文人名提取，避免 OpenClaw 被拆分
        # TODO: 需要更复杂的 NER 模型才能准确识别英文人名
        return set()
    
    def _extract_companies(self, text: str) -> Set[str]:
        """提取公司名"""
        companies = set()
        # 匹配 "X公司" / "X集团" / "X组织"
        for pattern in [r'([\u4e00-\u9fff]{2,10})(?:公司|集团|组织|机构|团队)',
                       r'([A-Z][a-zA-Z]+)\s+(?:Inc|Corp|Ltd|Group|LLC)']:
            for match in re.findall(pattern, text):
                companies.add(match)
        return companies
    
    def _extract_concepts(self, text: str) -> Set[str]:
        """提取概念（被引用的术语）"""
        concepts = set()
        # 匹配被引用的术语：「X」/ "X" / 'X'
        for pattern in [r'[「"]([^」"]{2,20})[」"]', r"'([^']{2,20})'"]:
            for match in re.findall(pattern, text):
                if len(match) > 1:
                    concepts.add(match)
        return concepts
    
    def _to_slug(self, name: str) -> str:
        """转换为 slug"""
        # 中文：直接拼音化或保留
        # 英文：转小写加连字符
        slug = name.lower().replace(' ', '-')
        return re.sub(r'[^a-z0-9\u4e00-\u9fff-]', '', slug)
    
    def _get_excerpt(self, text: str, keyword: str, context_chars: int = 50) -> str:
        """获取关键词周围的上下文"""
        idx = text.find(keyword)
        if idx == -1:
            return ""
        start = max(0, idx - context_chars)
        end = min(len(text), idx + len(keyword) + context_chars)
        excerpt = text[start:end].strip()
        return f"...{excerpt}..."


class BrainWriter:
    """Brain 页面写入器"""
    
    def __init__(self):
        self.brain_root = BRAIN_ROOT
        
    def write_entity(self, entity: Entity) -> bool:
        """写入实体页面"""
        type_dir = self.brain_root / entity.type
        type_dir.mkdir(parents=True, exist_ok=True)
        
        page_path = type_dir / f"{entity.slug}.md"
        
        # 检查是否已存在
        if page_path.exists():
            # 追加 Timeline 条目
            self._append_timeline(page_path, entity)
        else:
            # 创建新页面
            self._create_page(page_path, entity)
        
        return True
    
    def _create_page(self, path: Path, entity: Entity):
        """创建新的实体页面"""
        content = f"""# {entity.name}

## Compiled Truth
<!-- 当前最准确、最核心的认知 -->

- **类型**: {entity.type}
- **首次出现**: {entity.timestamp}
- **来源**: {entity.source}

{entity.excerpt}

---

## Timeline

### {entity.timestamp}
- 首次出现于：{entity.source}
{entity.excerpt}

---

## Backlinks

- {entity.source}

"""
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _append_timeline(self, path: Path, entity: Entity):
        """追加 Timeline 条目"""
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 在 Timeline 部分追加新条目
        timeline_entry = f"\n### {entity.timestamp}\n- 来源：{entity.source}\n{entity.excerpt}\n"
        
        if '## Timeline' in content:
            content = content.replace(
                '## Timeline',
                f'## Timeline{timeline_entry}'
            )
        else:
            content += f"\n## Timeline\n{timeline_entry}"
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)


def process_source(text: str, source: str = "manual") -> List[Entity]:
    """处理文本，提取实体并写入 Brain"""
    extractor = EntityExtractor()
    writer = BrainWriter()
    
    # 提取实体
    entities = extractor.extract(text, source)
    
    # 去重
    seen = set()
    unique_entities = []
    for e in entities:
        key = (e.type, e.slug)
        if key not in seen:
            seen.add(key)
            unique_entities.append(e)
    
    # 写入 Brain
    written = []
    for entity in unique_entities:
        writer.write_entity(entity)
        written.append(entity)
    
    return written


def fix_broken_references() -> int:
    """修复断裂的引用（简化版）"""
    fixed = 0
    
    # 构建已知实体列表
    known_entities = set()
    for type_dir in BRAIN_TYPES:
        dir_path = BRAIN_ROOT / type_dir
        if dir_path.exists():
            for page in dir_path.glob('*.md'):
                known_entities.add(page.stem)
    
    # 扫描所有页面，检查 Backlinks
    for type_dir in BRAIN_TYPES:
        dir_path = BRAIN_ROOT / type_dir
        if not dir_path.exists():
            continue
        
        for page in dir_path.glob('*.md'):
            with open(page, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否有 Backlinks 引用不存在的实体
            if '## Backlinks' not in content:
                continue
            
            # 简化：只检查是否有断裂引用标记
            # TODO: 完整实现需要解析 [[slug]] 格式的引用
            
    return fixed


def dream_cycle() -> Dict:
    """Dream Cycle：每日记忆复合"""
    print("=" * 60)
    print("Dream Cycle 开始")
    print("=" * 60)
    
    # Phase 1: 扫描今天的记忆文件
    today = datetime.now().strftime('%Y-%m-%d')
    memory_file = Path(f'/root/.openclaw/workspace-general-agent/memory/{today}.md')
    
    if not memory_file.exists():
        print(f"今日记忆文件不存在: {memory_file}")
        return {"status": "skipped", "reason": "no_memory_file"}
    
    print(f"\n📂 读取今日记忆: {memory_file}")
    with open(memory_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Phase 2: 实体提取
    print("\n🔍 Phase 1: 实体扫描")
    entities = process_source(content, source=f"memory/{today}")
    print(f"   检测到 {len(entities)} 个实体")
    
    # Phase 3: 修复引用（简化版）
    print("\n🔗 Phase 2: 引用修复")
    fixed = fix_broken_references()
    print(f"   修复 {fixed} 个断裂引用")
    
    # Phase 4: 同步
    print("\n📤 Phase 3: 同步")
    print("   更新 brain index")
    update_brain_index()
    
    print("\n✅ Dream Cycle 完成")
    return {
        "status": "ok",
        "entities_found": len(entities),
        "entities_written": len(entities)
    }


def update_brain_index():
    """更新 Brain 索引"""
    index_path = BRAIN_ROOT / 'index.md'
    
    # 扫描所有实体页面
    entries = []
    for type_dir in BRAIN_TYPES:
        dir_path = BRAIN_ROOT / type_dir
        if dir_path.exists():
            for page in dir_path.glob('*.md'):
                with open(page, 'r', encoding='utf-8') as f:
                    first_line = f.readline().strip()
                    if first_line.startswith('# '):
                        name = first_line[2:]
                        entries.append(f"- `{type_dir}/{page.stem}` — {name}")
    
    # 写入索引
    content = f"""# Brain Index — {datetime.now().strftime('%Y-%m-%d')}

## 类型索引

"""
    for type_dir in BRAIN_TYPES:
        content += f"### {type_dir.capitalize()}\n"
        type_entries = [e for e in entries if e.startswith(f"- `{type_dir}/")]
        if type_entries:
            content += '\n'.join(type_entries) + '\n'
        else:
            content += "_暂无_\n"
        content += '\n'
    
    content += f"""---

*最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
"""
    
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(content)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Entity Extraction Pipeline')
    parser.add_argument('--source', help='要处理的文本内容')
    parser.add_argument('--file', help='要处理的记忆文件路径')
    parser.add_argument('--dream-cycle', action='store_true', help='执行 Dream Cycle')
    
    args = parser.parse_args()
    
    if args.dream_cycle:
        result = dream_cycle()
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.source:
        entities = process_source(args.source, source="cli")
        print(f"检测到 {len(entities)} 个实体:")
        for e in entities:
            print(f"  - [{e.type}] {e.name}")
    elif args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            content = f.read()
        entities = process_source(content, source=args.file)
        print(f"从 {args.file} 检测到 {len(entities)} 个实体:")
        for e in entities:
            print(f"  - [{e.type}] {e.name}")
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
