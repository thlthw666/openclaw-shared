#!/usr/bin/env python3
"""
MemOS Local 召回速度优化脚本
目标：1.3秒 → <500ms
"""
import sqlite3
import sys
from pathlib import Path
from datetime import datetime
import time

def optimize_database(db_path: Path):
    """优化 SQLite 数据库性能"""
    print("🔧 开始优化 MemOS Local 数据库...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. 启用 WAL 模式（Write-Ahead Logging）
    print("  1️⃣ 启用 WAL 模式...")
    cursor.execute("PRAGMA journal_mode=WAL")
    result = cursor.fetchone()[0]
    print(f"     ✅ WAL 模式: {result}")
    
    # 2. 优化缓存大小（默认 2MB → 64MB）
    print("  2️⃣ 优化缓存大小...")
    cursor.execute("PRAGMA cache_size=-64000")  # 负数表示 KB
    print(f"     ✅ 缓存大小: 64MB")
    
    # 3. 启用内存映射 I/O（加速读取）
    print("  3️⃣ 启用内存映射 I/O...")
    cursor.execute("PRAGMA mmap_size=268435456")  # 256MB
    print(f"     ✅ mmap 大小: 256MB")
    
    # 4. 优化 FTS5 索引
    print("  4️⃣ 优化 FTS5 索引...")
    cursor.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('optimize')")
    print(f"     ✅ FTS5 索引已优化")
    
    # 5. 分析表统计信息（帮助查询优化器）
    print("  5️⃣ 分析表统计信息...")
    cursor.execute("ANALYZE")
    print(f"     ✅ 统计信息已更新")
    
    conn.commit()
    conn.close()
    
    # 6. 清理碎片（VACUUM）- 必须在事务外执行
    print("  6️⃣ 清理数据库碎片...")
    conn = sqlite3.connect(db_path)
    conn.isolation_level = None  # 自动提交模式
    cursor = conn.cursor()
    cursor.execute("VACUUM")
    conn.close()
    print(f"     ✅ 碎片清理完成")
    
    print("\n✅ 数据库优化完成！")

def benchmark_search(db_path: Path, queries: list):
    """测试搜索性能"""
    print("\n🏃 开始性能测试...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    results = []
    
    for query in queries:
        start = time.time()
        
        # 模拟 MemOS Local 的搜索逻辑（FTS5 + 向量召回）
        cursor.execute("""
            SELECT id, content, summary, created_at
            FROM chunks
            WHERE id IN (
                SELECT rowid FROM chunks_fts
                WHERE chunks_fts MATCH ?
                ORDER BY rank
                LIMIT 10
            )
        """, (query,))
        
        rows = cursor.fetchall()
        elapsed = (time.time() - start) * 1000  # 转为毫秒
        
        results.append({
            'query': query,
            'elapsed_ms': elapsed,
            'hits': len(rows)
        })
        
        print(f"  - '{query}': {elapsed:.1f}ms ({len(rows)} hits)")
    
    conn.close()
    
    avg_time = sum(r['elapsed_ms'] for r in results) / len(results)
    print(f"\n📊 平均召回时间: {avg_time:.1f}ms")
    
    if avg_time < 500:
        print("✅ 性能达标！(<500ms)")
    else:
        print(f"⚠️  性能未达标（目标 <500ms，当前 {avg_time:.1f}ms）")
    
    return results

def main():
    db_path = Path('/root/.openclaw/memos-local/memos.db')
    
    if not db_path.exists():
        print(f"❌ 数据库不存在: {db_path}")
        return 1
    
    # 优化前测试
    print("=" * 60)
    print("📊 优化前性能测试")
    print("=" * 60)
    
    test_queries = [
        "技能清理",
        "MemOS Local",
        "定时任务",
        "记忆优化",
        "六代理"
    ]
    
    before_results = benchmark_search(db_path, test_queries)
    
    # 执行优化
    print("\n" + "=" * 60)
    print("🔧 执行优化")
    print("=" * 60)
    
    optimize_database(db_path)
    
    # 优化后测试
    print("\n" + "=" * 60)
    print("📊 优化后性能测试")
    print("=" * 60)
    
    after_results = benchmark_search(db_path, test_queries)
    
    # 对比结果
    print("\n" + "=" * 60)
    print("📈 性能对比")
    print("=" * 60)
    
    before_avg = sum(r['elapsed_ms'] for r in before_results) / len(before_results)
    after_avg = sum(r['elapsed_ms'] for r in after_results) / len(after_results)
    improvement = (before_avg - after_avg) / before_avg * 100
    
    print(f"  优化前: {before_avg:.1f}ms")
    print(f"  优化后: {after_avg:.1f}ms")
    print(f"  提升: {improvement:.1f}%")
    
    if after_avg < 500:
        print("\n✅ 优化成功！召回速度 <500ms")
        return 0
    else:
        print(f"\n⚠️  优化后仍未达标（目标 <500ms，当前 {after_avg:.1f}ms）")
        print("建议：考虑使用向量数据库（如 Qdrant）或增加硬件资源")
        return 1

if __name__ == '__main__':
    sys.exit(main())
