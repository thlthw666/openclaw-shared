#!/usr/bin/env python3
"""
Skill Evolution Cron - 技能进化定时任务

功能：
1. 每日增量编译所有技能 wiki
2. 每周增量计算知识图谱
3. 每周生成 Review 报告
4. 每月全量健康检查

使用方式：
# 每日任务（02:00 执行）
0 2 * * * python3 ~/.openclaw/scripts/skill_evolution_cron.py --daily

# 每周任务（周日 02:00 执行）
0 2 * * 0 python3 ~/.openclaw/scripts/skill_evolution_cron.py --weekly

# 每月任务（每月 1 号 03:00 执行）
0 3 1 * * python3 ~/.openclaw/scripts/skill_evolution_cron.py --monthly

# 完整任务（用于测试）
python3 ~/.openclaw/scripts/skill_evolution_cron.py --all
"""

import json
import sys
import time
from pathlib import Path
from datetime import datetime

# 添加脚本路径
sys.path.insert(0, str(Path.home() / ".openclaw" / "scripts"))

# 导入增量计算引擎
from incremental_cache import IncrementalCache

# 导入相关脚本
SKILL_EVOLUTION_ORCHESTRATOR = Path.home() / ".openclaw" / "scripts" / "skill_evolution_orchestrator.py"
INCREMENTAL_COMPILER = Path.home() / ".openclaw" / "skills" / "skill-wiki-evolver" / "scripts" / "incremental_compiler.py"
GRAPH_RELEVANCE = Path.home() / ".openclaw" / "scripts" / "skill_graph_relevance_incremental.py"
REVIEW = Path.home() / ".openclaw" / "scripts" / "skill_review.py"

# 输出目录
OUTPUT_DIR = Path.home() / ".openclaw" / "shared-memory"
LOG_FILE = OUTPUT_DIR / "skill-evolution-cron.log"

# ============================================================================
# 日志
# ============================================================================

def log(message: str, level: str = "INFO"):
    """写入日志"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] [{level}] {message}\n"
    
    print(log_line.strip())
    
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_line)


def run_command(command: list, description: str) -> bool:
    """运行命令并记录结果"""
    import subprocess
    
    log(f"开始: {description}")
    start_time = time.time()
    
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300  # 5 分钟超时
        )
        
        elapsed = time.time() - start_time
        
        if result.returncode == 0:
            log(f"完成: {description} (耗时 {elapsed:.1f}秒)")
            return True
        else:
            log(f"失败: {description} - {result.stderr[:200]}", "ERROR")
            return False
    
    except subprocess.TimeoutExpired:
        log(f"超时: {description} (超过 5 分钟)", "ERROR")
        return False
    
    except Exception as e:
        log(f"异常: {description} - {e}", "ERROR")
        return False


# ============================================================================
# 任务
# ============================================================================

def daily_task():
    """每日任务：增量编译所有技能 wiki"""
    log("=" * 60)
    log("开始每日任务：增量编译")
    log("=" * 60)
    
    # 增量编译所有技能
    success = run_command(
        [sys.executable, str(INCREMENTAL_COMPILER), "--all"],
        "增量编译所有技能 wiki"
    )
    
    if success:
        log("✅ 每日任务完成")
    else:
        log("❌ 每日任务失败", "ERROR")
    
    return success


def weekly_task():
    """每周任务：增量计算知识图谱 + 生成 Review 报告"""
    log("=" * 60)
    log("开始每周任务：知识图谱 + Review")
    log("=" * 60)
    
    results = {}
    
    # 1. 增量计算知识图谱
    results['graph'] = run_command(
        [sys.executable, str(GRAPH_RELEVANCE), "--export"],
        "增量计算知识图谱"
    )
    
    # 2. 生成 Review 报告
    results['review'] = run_command(
        [sys.executable, str(REVIEW), "--scan"],
        "生成 Review 报告"
    )
    
    # 3. 更新 evolution orchestrator
    if SKILL_EVOLUTION_ORCHESTRATOR.exists():
        results['orchestrator'] = run_command(
            [sys.executable, str(SKILL_EVOLUTION_ORCHESTRATOR), "--all"],
            "运行技能进化编排器"
        )
    
    success = all(results.values())
    
    if success:
        log("✅ 每周任务完成")
    else:
        failed = [k for k, v in results.items() if not v]
        log(f"❌ 每周任务部分失败: {', '.join(failed)}", "ERROR")
    
    return success


def monthly_task():
    """每月任务：全量健康检查"""
    log("=" * 60)
    log("开始每月任务：全量健康检查")
    log("=" * 60)
    
    results = {}
    
    # 1. 强制全量编译
    results['full_compile'] = run_command(
        [sys.executable, str(INCREMENTAL_COMPILER), "--all", "--force"],
        "强制全量编译"
    )
    
    # 2. 强制全量计算知识图谱
    results['full_graph'] = run_command(
        [sys.executable, str(GRAPH_RELEVANCE), "--export", "--force"],
        "强制全量计算知识图谱"
    )
    
    # 3. Louvain 社区检测
    community_detection = Path.home() / ".openclaw" / "scripts" / "skill_community_detection.py"
    if community_detection.exists():
        results['community'] = run_command(
            [sys.executable, str(community_detection)],
            "Louvain 社区检测"
        )
    
    success = all(results.values())
    
    if success:
        log("✅ 每月任务完成")
    else:
        failed = [k for k, v in results.items() if not v]
        log(f"❌ 每月任务部分失败: {', '.join(failed)}", "ERROR")
    
    return success


def all_tasks():
    """完整任务（用于测试）"""
    log("=" * 60)
    log("开始完整任务：每日 + 每周 + 每月")
    log("=" * 60)
    
    results = {}
    
    results['daily'] = daily_task()
    results['weekly'] = weekly_task()
    results['monthly'] = monthly_task()
    
    success = all(results.values())
    
    log("=" * 60)
    if success:
        log("✅ 完整任务完成")
    else:
        failed = [k for k, v in results.items() if not v]
        log(f"❌ 完整任务部分失败: {', '.join(failed)}", "ERROR")
    
    return success


def show_stats():
    """显示统计信息"""
    print("\n📊 技能进化 Cron 统计\n")
    
    # 增量缓存统计
    cache = IncrementalCache()
    cache_files = list(cache.cache_dir.glob("*.json")) if cache.cache_dir.exists() else []
    cache_size = sum(f.stat().st_size for f in cache_files) / 1024 / 1024
    
    print(f"增量缓存:")
    print(f"  目录: {cache.cache_dir}")
    print(f"  条目: {len(cache_files)}")
    print(f"  大小: {cache_size:.1f} MB\n")
    
    # 相关性矩阵统计
    matrix_file = Path.home() / ".openclaw" / "shared-memory" / "skill-relevance-matrix.json"
    if matrix_file.exists():
        with open(matrix_file, 'r') as f:
            matrix = json.load(f)
        
        total_pairs = sum(len(v) for v in matrix.values())
        
        print(f"相关性矩阵:")
        print(f"  文件: {matrix_file}")
        print(f"  技能数: {len(matrix)}")
        print(f"  相关对数: {total_pairs}\n")
    
    # Review 报告统计
    review_file = Path.home() / ".openclaw" / "shared-memory" / "skill-review-report.md"
    if review_file.exists():
        print(f"Review 报告:")
        print(f"  文件: {review_file}")
        print(f"  大小: {review_file.stat().st_size / 1024:.1f} KB\n")


# ============================================================================
# CLI 入口
# ============================================================================

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Skill Evolution Cron - 技能进化定时任务")
    parser.add_argument('--daily', action='store_true', help='每日任务：增量编译')
    parser.add_argument('--weekly', action='store_true', help='每周任务：知识图谱 + Review')
    parser.add_argument('--monthly', action='store_true', help='每月任务：全量健康检查')
    parser.add_argument('--all', action='store_true', help='完整任务（测试用）')
    parser.add_argument('--stats', action='store_true', help='显示统计信息')
    
    args = parser.parse_args()
    
    if args.stats:
        show_stats()
    
    elif args.daily:
        daily_task()
    
    elif args.weekly:
        weekly_task()
    
    elif args.monthly:
        monthly_task()
    
    elif args.all:
        all_tasks()
    
    else:
        parser.print_help()
        print("\n📝 使用示例:")
        print("  # 每日任务（02:00 执行）")
        print("  0 2 * * * python3 ~/.openclaw/scripts/skill_evolution_cron.py --daily")
        print()
        print("  # 每周任务（周日 02:00 执行）")
        print("  0 2 * * 0 python3 ~/.openclaw/scripts/skill_evolution_cron.py --weekly")
        print()
        print("  # 每月任务（每月 1 号 03:00 执行）")
        print("  0 3 1 * * python3 ~/.openclaw/scripts/skill_evolution_cron.py --monthly")
        print()
        print("  # 完整任务（测试用）")
        print("  python3 ~/.openclaw/scripts/skill_evolution_cron.py --all")


if __name__ == "__main__":
    main()
