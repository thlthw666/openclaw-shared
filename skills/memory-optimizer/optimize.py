#!/usr/bin/env python3
"""
Memory Optimizer - SimplerMem集成优化脚本

Usage:
    python3 optimize.py [--date YYYY-MM-DD] [--batch] [--days N]

Examples:
    python3 optimize.py                     # 优化今天
    python3 optimize.py --date 2026-02-11  # 优化指定日期
    python3 optimize.py --batch --days 7   # 批量优化7天
"""

import os
import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path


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
    script_workspace = Path(__file__).resolve().parents[2]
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

# 优先当前工作区，回退默认工作区以补充 common memory 依赖
sys.path.insert(0, str(WORKSPACE))
if WORKSPACE != DEFAULT_WORKSPACE and DEFAULT_WORKSPACE.exists():
    sys.path.append(str(DEFAULT_WORKSPACE))

SimpleMemPreprocessor = None
PREPROCESSOR_IMPORT_ERROR = None

try:
    from memory.simplemem_integration import SimpleMemPreprocessor
except Exception as e:  # pragma: no cover - 运行时降级
    PREPROCESSOR_IMPORT_ERROR = str(e)


class MemoryOptimizer:
    """记忆优化器 - SimplerMem集成"""

    def __init__(self,
                 time_normalization=True,
                 density_filtering=True,
                 density_threshold=0.35,
                 verbose=True):
        """
        初始化优化器

        Args:
            time_normalization: 启用时间归一化
            density_filtering: 启用密度过滤
            density_threshold: 密度阈值（低于此值丢弃）
            verbose: 详细输出
        """
        self.verbose = verbose
        self.init_error = None

        if SimpleMemPreprocessor is None:
            self.preprocessor = None
            self.init_error = (
                '无法导入 memory.simplemem_integration.SimpleMemPreprocessor，'
                f'错误: {PREPROCESSOR_IMPORT_ERROR}'
            )
        else:
            self.preprocessor = SimpleMemPreprocessor(
                enabled=True,
                time_normalization=time_normalization,
                density_filtering=density_filtering,
                density_threshold=density_threshold
            )

        self.stats = {
            'original_lines': 0,
            'original_tokens': 0,
            'optimized_lines': 0,
            'optimized_tokens': 0,
            'filtered_out': 0,
            'time_normalized': 0
        }

    @staticmethod
    def _compression_ratio(original_size: int, optimized_size: int) -> float:
        if original_size <= 0:
            return 0.0
        return (1 - optimized_size / original_size) * 100

    def optimize_file(self, date_str):
        """
        优化指定日期的记忆文件

        Args:
            date_str: YYYY-MM-DD格式日期

        Returns:
            dict: 优化统计信息
        """
        if self.init_error:
            return {
                'success': False,
                'error': self.init_error
            }

        memory_dir = WORKSPACE / 'memory'
        input_file = memory_dir / f'{date_str}.md'
        output_file = memory_dir / f'{date_str}.optimized.md'

        if not memory_dir.exists():
            return {
                'success': False,
                'error': f'记忆目录不存在: {memory_dir}'
            }

        if not input_file.exists():
            return {
                'success': False,
                'error': f'文件不存在: {input_file}'
            }

        # 读取原始内容
        with open(input_file, 'r', encoding='utf-8') as f:
            original_content = f.read()

        if self.verbose:
            print(f"📁 工作区: {WORKSPACE}")
            print(f"📖 读取文件: {input_file}")
            print(f"   原始大小: {len(original_content)} 字符")

        # 应用SimplerMem优化
        result = self.preprocessor.process_memory_text(original_content)

        # 更新统计信息
        self.stats['original_lines'] += original_content.count('\n')
        self.stats['original_tokens'] += len(original_content.split())

        if result.get('should_store', True):
            optimized_content = result.get('content', '')
            self.stats['optimized_lines'] += optimized_content.count('\n')
            self.stats['optimized_tokens'] += len(optimized_content.split())

            # 统计时间归一化次数
            metadata = result.get('metadata', {}) or {}
            self.stats['time_normalized'] += metadata.get('time_replacements', 0)
        else:
            optimized_content = "# [SimplerMem过滤] 该文件密度过低，未保存\n"
            self.stats['filtered_out'] += 1

        # 写入优化后的文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(optimized_content)

        compression_ratio = self._compression_ratio(len(original_content), len(optimized_content))

        if self.verbose:
            print(f"✅ 优化完成: {output_file}")
            print(f"   优化大小: {len(optimized_content)} 字符")
            print(f"   压缩率: {compression_ratio:.1f}%")

            metadata = result.get('metadata', {}) or {}
            density_score = metadata.get('density_score')
            if isinstance(density_score, (int, float)):
                print(f"   密度分数: {density_score:.2f}")

        return {
            'success': True,
            'workspace': str(WORKSPACE),
            'input_file': str(input_file),
            'output_file': str(output_file),
            'original_size': len(original_content),
            'optimized_size': len(optimized_content),
            'compression_ratio': compression_ratio,
            'metadata': result.get('metadata', {})
        }

    def optimize_batch(self, days=7):
        """
        批量优化最近N天的记忆

        Args:
            days: 天数

        Returns:
            list: 优化结果列表
        """
        results = []
        today = datetime.now()

        for i in range(days):
            date = today - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')

            if self.verbose:
                print(f"\n{'=' * 60}")
                print(f"处理日期: {date_str}")
                print(f"{'=' * 60}")

            result = self.optimize_file(date_str)
            results.append(result)

        return results

    def print_summary(self):
        """打印优化摘要"""
        print("\n" + "=" * 60)
        print("📊 优化摘要")
        print("=" * 60)
        print(f"📁 工作区: {WORKSPACE}")
        print(f"原始记录: {self.stats['original_lines']} 行, {self.stats['original_tokens']} tokens")
        print(f"优化后: {self.stats['optimized_lines']} 行, {self.stats['optimized_tokens']} tokens")

        if self.stats['original_tokens'] > 0:
            token_saved = (1 - self.stats['optimized_tokens'] / self.stats['original_tokens']) * 100
            print(f"Token节省: {token_saved:.1f}%")

        print(f"时间归一化: {self.stats['time_normalized']} 处")
        print(f"过滤文件: {self.stats['filtered_out']} 个")
        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description='SimplerMem记忆优化器')
    parser.add_argument('--date', type=str, help='指定日期 (YYYY-MM-DD)')
    parser.add_argument('--batch', action='store_true', help='批量模式')
    parser.add_argument('--days', type=int, default=7, help='批量处理天数')
    parser.add_argument('--threshold', type=float, default=0.35, help='密度阈值')
    parser.add_argument('--quiet', action='store_true', help='静默模式')

    args = parser.parse_args()

    optimizer = MemoryOptimizer(
        density_threshold=args.threshold,
        verbose=not args.quiet
    )

    if args.batch:
        # 批量优化
        results = optimizer.optimize_batch(days=args.days)
        failed = [r for r in results if not r.get('success')]
        if failed:
            print(f"⚠️ 批量处理有 {len(failed)} 个失败")
    else:
        # 单文件优化
        date_str = args.date if args.date else datetime.now().strftime('%Y-%m-%d')
        result = optimizer.optimize_file(date_str)

        if not result['success']:
            print(f"❌ 错误: {result['error']}")
            return 1

    # 打印摘要
    optimizer.print_summary()

    print("\n💡 下一步:")
    print("1. 审核优化结果 (*.optimized.md)")
    print("2. 确认无误后替换原文件:")
    print("   mv memory/YYYY-MM-DD.optimized.md memory/YYYY-MM-DD.md")

    return 0


if __name__ == '__main__':
    sys.exit(main())
