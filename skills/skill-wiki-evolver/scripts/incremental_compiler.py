#!/usr/bin/env python3
"""
Skill Wiki Incremental Compiler - 增量编译脚本

功能：
1. 增量编译技能 wiki（只编译变化的文件）
2. 基于 CocoIndex 的增量计算思想
3. 集成到 evolve_v2.py 的两步流程

核心设计：
- 缓存键 = hash(函数源码) + hash(输入内容)
- 状态验证 = wiki 目录 mtime
- 变化时自动重算，未变化时复用缓存
"""

import hashlib
import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

# 导入增量计算引擎
sys.path.insert(0, str(Path.home() / ".openclaw" / "scripts"))
from incremental_cache import incremental, skill_wiki_state, file_mtime_state, IncrementalCache

# ============================================================================
# 配置
# ============================================================================

SKILLS_DIR = Path.home() / ".openclaw" / "skills"
CACHE_DIR = Path.home() / ".openclaw" / ".incremental_cache" / "wiki_compiler"

# ============================================================================
# 核心增量编译函数
# ============================================================================

@incremental(state_fn=None, verbose=False)
def compile_single_article(article_path: str, compiled_dir: str) -> Dict[str, Any]:
    """
    编译单篇文章（带缓存）
    
    Args:
        article_path: 原始文章路径
        compiled_dir: 编译输出目录
    
    Returns:
        编译结果字典
    """
    article_path = Path(article_path)
    compiled_dir = Path(compiled_dir)
    
    # 读取原始内容
    with open(article_path, 'r', encoding='utf-8') as f:
        raw_content = f.read()
    
    # 读取元数据
    metadata = {}
    if raw_content.startswith('---'):
        parts = raw_content.split('---', 2)
        if len(parts) >= 3:
            metadata_str = parts[1].strip()
            for line in metadata_str.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()
            raw_content = parts[2].strip()
    
    # 简单编译（实际应用中会用 LLM）
    # 这里只是一个示例，实际应该调用 LLM 进行分析
    compiled = {
        'source': str(article_path),
        'metadata': metadata,
        'content_hash': hashlib.sha256(raw_content.encode()).hexdigest()[:16],
        'compiled_at': datetime.now().isoformat(),
        'content_preview': raw_content[:200] + '...' if len(raw_content) > 200 else raw_content,
        'word_count': len(raw_content),
    }
    
    # 写入编译结果
    compiled_file = compiled_dir / f"{article_path.stem}.compiled.json"
    with open(compiled_file, 'w', encoding='utf-8') as f:
        json.dump(compiled, f, ensure_ascii=False, indent=2)
    
    return compiled


def compile_wiki_incremental(skill_name: str, force: bool = False) -> Dict[str, Any]:
    """
    增量编译技能 wiki
    
    核心逻辑：
    1. 检查 wiki/raw/ 目录的 mtime
    2. 如果 mtime 没变，直接返回缓存
    3. 如果 mtime 变了，只重新编译变化的文件
    
    Args:
        skill_name: 技能名称
        force: 是否强制全量编译
    
    Returns:
        编译结果统计
    """
    skill_path = SKILLS_DIR / skill_name
    wiki_path = skill_path / "wiki"
    raw_path = wiki_path / "raw"
    compiled_path = wiki_path / "compiled"
    
    if not wiki_path.exists():
        return {
            "success": False,
            "error": f"Wiki 目录不存在: {wiki_path}",
            "skill": skill_name,
            "compiled_count": 0,
            "skipped_count": 0,
        }
    
    # 确保目录存在
    raw_path.mkdir(parents=True, exist_ok=True)
    compiled_path.mkdir(parents=True, exist_ok=True)
    
    # 获取所有原始文件
    raw_files = list(raw_path.glob("*.md"))
    
    if not raw_files:
        return {
            "success": True,
            "skill": skill_name,
            "message": "没有原始文件需要编译",
            "compiled_count": 0,
            "skipped_count": 0,
        }
    
    # 统计
    compiled_count = 0
    skipped_count = 0
    errors = []
    
    start_time = time.time()
    
    for raw_file in raw_files:
        try:
            # 检查是否需要编译
            compiled_file = compiled_path / f"{raw_file.stem}.compiled.json"
            
            if not force:
                # 检查文件 mtime
                if compiled_file.exists():
                    compiled_mtime = compiled_file.stat().st_mtime
                    raw_mtime = raw_file.stat().st_mtime
                    
                    if raw_mtime <= compiled_mtime:
                        # 原始文件没有变化，跳过
                        skipped_count += 1
                        continue
            
            # 执行编译（带增量缓存）
            result = compile_single_article(str(raw_file), str(compiled_path))
            
            compiled_count += 1
            
        except Exception as e:
            errors.append({
                "file": str(raw_file),
                "error": str(e)
            })
    
    elapsed = time.time() - start_time
    
    return {
        "success": len(errors) == 0,
        "skill": skill_name,
        "total_files": len(raw_files),
        "compiled_count": compiled_count,
        "skipped_count": skipped_count,
        "error_count": len(errors),
        "errors": errors[:5] if errors else [],
        "elapsed_seconds": round(elapsed, 2),
    }


# ============================================================================
# 批量增量编译
# ============================================================================

def compile_all_skills_incremental(force: bool = False, max_skills: int = None) -> List[Dict]:
    """
    增量编译所有技能的 wiki
    
    Args:
        force: 是否强制全量编译
        max_skills: 最大处理技能数（用于测试）
    
    Returns:
        所有技能的编译结果列表
    """
    results = []
    
    # 获取所有技能
    skills = []
    for skill_dir in SKILLS_DIR.iterdir():
        if skill_dir.is_dir() and (skill_dir / "wiki" / "raw").exists():
            skills.append(skill_dir.name)
    
    # 限制数量
    if max_skills:
        skills = skills[:max_skills]
    
    print(f"📊 发现 {len(skills)} 个技能有 wiki 目录")
    print(f"{'='*60}")
    
    for i, skill_name in enumerate(skills, 1):
        print(f"[{i}/{len(skills)}] 编译 {skill_name}...", end=" ")
        
        result = compile_wiki_incremental(skill_name, force=force)
        results.append(result)
        
        if result['success']:
            if result['compiled_count'] > 0:
                print(f"✅ 编译 {result['compiled_count']} 个")
            else:
                print(f"⏭️  跳过 {result['skipped_count']} 个")
        else:
            print(f"❌ 错误: result.get('error', 'Unknown')[:50]")
    
    # 汇总统计
    total_compiled = sum(r['compiled_count'] for r in results)
    total_skipped = sum(r['skipped_count'] for r in results)
    total_errors = sum(r['error_count'] for r in results)
    
    print(f"\n{'='*60}")
    print(f"📊 汇总统计:")
    print(f"  总技能数: {len(results)}")
    print(f"  成功: {len([r for r in results if r['success']])}")
    print(f"  失败: {len([r for r in results if not r['success']])}")
    print(f"  编译: {total_compiled} 个")
    print(f"  跳过: {total_skipped} 个")
    print(f"  错误: {total_errors} 个")
    
    return results


# ============================================================================
# CLI 入口
# ============================================================================

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Skill Wiki 增量编译器")
    parser.add_argument('--skill', type=str, help='技能名称（单个）')
    parser.add_argument('--all', action='store_true', help='编译所有技能')
    parser.add_argument('--force', action='store_true', help='强制全量编译（忽略缓存）')
    parser.add_argument('--max-skills', type=int, help='最大处理技能数（用于测试）')
    parser.add_argument('--stats', action='store_true', help='显示缓存统计')
    parser.add_argument('--clear-cache', action='store_true', help='清空缓存')
    
    args = parser.parse_args()
    
    if args.stats:
        # 显示缓存统计
        cache = IncrementalCache(str(CACHE_DIR))
        cache_files = list(CACHE_DIR.glob("*.json")) if CACHE_DIR.exists() else []
        print(f"📊 缓存统计:")
        print(f"  缓存目录: {CACHE_DIR}")
        print(f"  缓存条目: {len(cache_files)}")
        print(f"  缓存大小: {sum(f.stat().st_size for f in cache_files) / 1024:.1f} KB")
        return
    
    if args.clear_cache:
        # 清空缓存
        cache = IncrementalCache(str(CACHE_DIR))
        cache.clear()
        print("✅ 缓存已清空")
        return
    
    if args.skill:
        # 编译单个技能
        result = compile_wiki_incremental(args.skill, force=args.force)
        
        print(f"\n📊 编译结果:")
        print(f"  技能: {result['skill']}")
        print(f"  状态: {'✅ 成功' if result['success'] else '❌ 失败'}")
        
        if 'message' in result:
            print(f"  消息: {result['message']}")
        else:
            print(f"  编译: {result['compiled_count']} 个")
            print(f"  跳过: {result['skipped_count']} 个")
            print(f"  耗时: {result.get('elapsed_seconds', 0)} 秒")
        
        if result.get('errors'):
            print(f"  错误:")
            for err in result['errors'][:3]:
                print(f"    - {err['file']}: {err['error'][:50]}")
    
    elif args.all:
        # 编译所有技能
        results = compile_all_skills_incremental(
            force=args.force,
            max_skills=args.max_skills
        )
        
        # 保存结果
        output_file = Path.home() / ".openclaw" / "shared-memory" / "wiki-compile-results.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "results": results
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n📄 结果已保存: {output_file}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
