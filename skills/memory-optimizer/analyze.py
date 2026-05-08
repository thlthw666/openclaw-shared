#!/usr/bin/env python3
"""
Memory Analyzer - 记忆质量分析工具

分析记忆文件的信息密度、时间准确性、噪声比例等指标

Usage:
    python3 analyze.py [--date YYYY-MM-DD] [--all]
"""

import os
import sys
import re
import argparse
from datetime import datetime
from pathlib import Path
from collections import Counter


DEFAULT_WORKSPACE = Path.home() / '.openclaw' / 'workspace'


def _is_workspace(path: Path) -> bool:
    return path.exists() and (path / 'memory').exists()


def _unique_paths(paths):
    seen = set()
    for p in paths:
        if not p:
            continue
        rp = str(Path(p).expanduser().resolve())
        if rp in seen:
            continue
        seen.add(rp)
        yield Path(rp)


def _discover_workspaces():
    base = Path.home() / '.openclaw'
    if not base.exists():
        return []
    return sorted([p for p in base.glob('workspace*') if p.is_dir()])


def resolve_workspace() -> Path:
    env_workspace = os.environ.get('OPENCLAW_WORKSPACE')
    script_workspace = Path(__file__).resolve().parents[2]  # <workspace>/skills/memory-optimizer/analyze.py
    cwd = Path.cwd()

    candidates = list(_unique_paths([
        env_workspace,
        script_workspace,
        cwd,
        cwd.parent,
        *_discover_workspaces(),
        DEFAULT_WORKSPACE,
    ]))

    valid = [candidate for candidate in candidates if _is_workspace(candidate)]
    if valid:
        def _rank(path: Path):
            memory_dir = path / 'memory'
            today_file = memory_dir / f"{datetime.now().strftime('%Y-%m-%d')}.md"
            try:
                latest_mtime = max((f.stat().st_mtime for f in memory_dir.glob('20*.md')), default=0)
            except Exception:
                latest_mtime = 0
            return (
                1 if today_file.exists() else 0,
                1 if (path / 'AGENTS.md').exists() else 0,
                int(latest_mtime),
                1 if path != DEFAULT_WORKSPACE else 0,
            )

        return max(valid, key=_rank)

    return Path(env_workspace).expanduser().resolve() if env_workspace else DEFAULT_WORKSPACE


WORKSPACE = resolve_workspace()

# 优先使用当前工作区；若模块不全，再回退到默认工作区补依赖
sys.path.insert(0, str(WORKSPACE))
if WORKSPACE != DEFAULT_WORKSPACE and DEFAULT_WORKSPACE.exists():
    sys.path.append(str(DEFAULT_WORKSPACE))

IMPORT_WARNING = None

try:
    from memory.processors.density_filter import DensityFilter
    from memory.processors.time_normalizer import TimeNormalizer
except Exception as e:  # pragma: no cover - 回退逻辑
    IMPORT_WARNING = f"memory.processors 导入失败，已启用简化评分器: {e}"

    class DensityFilter:  # fallback
        def __init__(self, threshold=0.35):
            self.threshold = threshold

        def score(self, text: str) -> float:
            stripped = text.strip()
            if not stripped:
                return 0.0

            length_score = min(len(stripped) / 80, 1.0)
            zh_words = len(re.findall(r'[\u4e00-\u9fff]{2,}', stripped))
            en_words = len(re.findall(r'[A-Za-z]{3,}', stripped))
            num_count = len(re.findall(r'\d+', stripped))
            punct_bonus = 1.0 if re.search(r'[。！？.!?，,；;:：]', stripped) else 0.0

            lexical_score = min((zh_words + en_words) / 4, 1.0)
            number_score = min(num_count / 2, 1.0)

            score = (
                0.20
                + 0.35 * lexical_score
                + 0.20 * number_score
                + 0.20 * length_score
                + 0.05 * punct_bonus
            )
            return max(0.0, min(score, 1.0))

    class TimeNormalizer:  # fallback
        def normalize_time_refs(self, text, base_date=None):
            return text, {'replacements': 0}


class MemoryAnalyzer:
    """记忆质量分析器"""

    def __init__(self):
        self.density_filter = DensityFilter(threshold=0.35)
        self.time_normalizer = TimeNormalizer()

    def analyze_file(self, date_str):
        """
        分析指定日期的记忆文件

        Args:
            date_str: YYYY-MM-DD格式日期

        Returns:
            dict: 分析报告
        """
        memory_dir = WORKSPACE / 'memory'
        file_path = memory_dir / f'{date_str}.md'

        if not memory_dir.exists():
            return {
                'success': False,
                'error': f'记忆目录不存在: {memory_dir}'
            }

        if not file_path.exists():
            return {
                'success': False,
                'error': f'文件不存在: {file_path}'
            }

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 基础统计
        lines = content.split('\n')
        total_lines = len(lines)
        total_chars = len(content)
        total_tokens = len(content.split())

        # 分析每一行的密度
        densities = []
        low_density_lines = 0

        for line in lines:
            if line.strip():
                score = self.density_filter.score(line)
                densities.append(score)
                if score < 0.35:
                    low_density_lines += 1

        avg_density = sum(densities) / len(densities) if densities else 0

        # 时间引用分析
        relative_time_patterns = [
            r'昨天', r'今天', r'明天', r'上午', r'下午', r'晚上',
            r'yesterday', r'today', r'tomorrow', r'morning', r'afternoon', r'evening',
            r'刚才', r'一会儿', r'稍后'
        ]

        relative_time_count = 0
        for pattern in relative_time_patterns:
            relative_time_count += len(re.findall(pattern, content, re.IGNORECASE))

        # 实体和关键词统计
        entities = re.findall(r'[\u4e00-\u9fff]{2,}|[A-Z][a-z]+', content)
        entity_counter = Counter(entities)
        top_entities = entity_counter.most_common(10)

        # 噪声检测
        noise_patterns = [
            r'^嗯+$', r'^好+$', r'^哦+$', r'^啊+$',
            r'^ok$', r'^okay$', r'^yeah$', r'^yes$',
            r'^哈哈+$', r'^呵呵+$'
        ]

        noise_lines = 0
        for line in lines:
            stripped = line.strip().lower()
            for pattern in noise_patterns:
                if re.match(pattern, stripped):
                    noise_lines += 1
                    break

        noise_ratio = (noise_lines / total_lines * 100) if total_lines > 0 else 0

        # 生成报告
        report = {
            'success': True,
            'date': date_str,
            'workspace': str(WORKSPACE),
            'file': str(file_path),
            'import_warning': IMPORT_WARNING,
            'basic_stats': {
                'total_lines': total_lines,
                'total_chars': total_chars,
                'total_tokens': total_tokens
            },
            'quality_metrics': {
                'avg_density': avg_density,
                'low_density_lines': low_density_lines,
                'low_density_ratio': (low_density_lines / total_lines * 100) if total_lines > 0 else 0,
                'noise_lines': noise_lines,
                'noise_ratio': noise_ratio
            },
            'time_analysis': {
                'relative_time_count': relative_time_count,
                'relative_time_ratio': (relative_time_count / total_lines * 100) if total_lines > 0 else 0
            },
            'top_entities': top_entities
        }

        return report

    def print_report(self, report):
        """打印格式化的分析报告"""
        if not report['success']:
            print(f"❌ 错误: {report['error']}")
            return

        print("\n" + "=" * 60)
        print(f"📊 记忆质量分析报告 ({report['date']})")
        print("=" * 60)
        print(f"📁 工作区: {report.get('workspace', str(WORKSPACE))}")

        if report.get('import_warning'):
            print(f"⚠️ {report['import_warning']}")

        # 基础统计
        stats = report['basic_stats']
        print(f"\n📝 基础统计:")
        print(f"   总行数: {stats['total_lines']}")
        print(f"   总字符: {stats['total_chars']}")
        print(f"   总tokens: {stats['total_tokens']}")

        # 质量指标
        quality = report['quality_metrics']
        print(f"\n🎯 质量指标:")

        # 密度评分
        density = quality['avg_density']
        density_icon = "✅" if density >= 0.6 else "⚠️" if density >= 0.35 else "❌"
        print(f"   平均密度: {density_icon} {density:.2f}")

        if quality['low_density_ratio'] > 0:
            print(f"   低密度行: {quality['low_density_lines']} ({quality['low_density_ratio']:.1f}%)")

        # 噪声评估
        noise_ratio = quality['noise_ratio']
        noise_icon = "✅" if noise_ratio < 5 else "⚠️" if noise_ratio < 15 else "❌"
        print(f"   噪声比例: {noise_icon} {noise_ratio:.1f}%")

        # 时间准确性
        time_analysis = report['time_analysis']
        time_ratio = time_analysis['relative_time_ratio']
        time_icon = "✅" if time_ratio < 10 else "⚠️" if time_ratio < 30 else "❌"
        print(f"\n⏰ 时间准确性:")
        print(f"   相对时间引用: {time_icon} {time_analysis['relative_time_count']} 处 ({time_ratio:.1f}%)")

        # 高频实体
        if report['top_entities']:
            print(f"\n🔑 高频实体 (Top 5):")
            for entity, count in report['top_entities'][:5]:
                print(f"   {entity}: {count}次")

        # 优化建议
        print(f"\n💡 优化建议:")
        suggestions = []

        if density < 0.5:
            token_save = (1 - density / 0.7) * 100
            suggestions.append(f"1. 运行密度过滤 (预计节省 {token_save:.0f}% tokens)")

        if time_ratio > 20:
            suggestions.append(f"2. 运行时间归一化 (发现 {time_analysis['relative_time_count']} 处相对时间)")

        if noise_ratio > 10:
            suggestions.append(f"3. 清理噪声对话 (噪声占比 {noise_ratio:.1f}%)")

        if suggestions:
            for suggestion in suggestions:
                print(f"   {suggestion}")
            print(f"\n执行: `python3 optimize.py --date {report['date']}` 应用优化")
        else:
            print("   ✅ 记忆质量良好，无需优化")

        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description='记忆质量分析工具')
    parser.add_argument('--date', type=str, help='指定日期 (YYYY-MM-DD)')
    parser.add_argument('--all', action='store_true', help='分析所有记忆文件')

    args = parser.parse_args()

    analyzer = MemoryAnalyzer()

    if args.all:
        # 分析所有文件
        memory_dir = WORKSPACE / 'memory'
        md_files = sorted(memory_dir.glob('20*.md'))

        if not md_files:
            print(f"❌ 错误: 未找到可分析文件，目录: {memory_dir}")
            return 1

        for file_path in md_files:
            date_str = file_path.stem
            report = analyzer.analyze_file(date_str)
            analyzer.print_report(report)
            print("\n")
    else:
        # 分析单个文件
        if args.date:
            date_str = args.date
        else:
            date_str = datetime.now().strftime('%Y-%m-%d')

        report = analyzer.analyze_file(date_str)
        analyzer.print_report(report)

        if not report['success']:
            return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
