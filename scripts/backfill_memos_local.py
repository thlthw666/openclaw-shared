#!/usr/bin/env python3
"""
MemOS Local 历史数据回填脚本 v2
将 memory/*.md 文件转换为对话格式并导入 MemOS Local
"""
import sqlite3
import sys
import uuid
import hashlib
from pathlib import Path
from datetime import datetime
import re

def generate_id():
    """生成唯一 ID"""
    return str(uuid.uuid4())

def content_hash(text: str) -> str:
    """计算内容哈希"""
    return hashlib.sha256(text.encode()).hexdigest()[:16]

def parse_markdown_to_turns(content: str, filename: str):
    """
    将 markdown 转换为对话轮次
    策略：每个 ## 标题段落视为一个 user 提问 + assistant 回答对
    """
    turns = []
    sections = []
    current_section = []
    current_title = None
    
    for line in content.split('\n'):
        if line.startswith('## '):
            # 保存上一段
            if current_section:
                text = '\n'.join(current_section).strip()
                if len(text) >= 50:
                    sections.append({
                        'title': current_title,
                        'content': text
                    })
            # 开始新段
            current_title = line[3:].strip()
            current_section = [line]
        else:
            current_section.append(line)
    
    # 保存最后一段
    if current_section:
        text = '\n'.join(current_section).strip()
        if len(text) >= 50:
            sections.append({
                'title': current_title,
                'content': text
            })
    
    # 转换为对话轮次
    for i, section in enumerate(sections):
        turn_id = generate_id()
        
        # user 提问（使用标题）
        turns.append({
            'turn_id': turn_id,
            'seq': 0,
            'role': 'user',
            'content': section['title'] or f"记忆段落 {i+1}",
            'summary': section['title'] or ''
        })
        
        # assistant 回答（使用内容）
        turns.append({
            'turn_id': turn_id,
            'seq': 1,
            'role': 'assistant',
            'content': section['content'],
            'summary': section['title'] or ''
        })
    
    return turns

def backfill_history(days: int = 30, dry_run: bool = False):
    """回填历史记忆到 MemOS Local"""
    memory_dir = Path('/root/.openclaw/workspace-general-agent/memory')
    db_path = Path('/root/.openclaw/memos-local/memos.db')
    
    if not db_path.exists():
        print(f"❌ 数据库不存在: {db_path}")
        return 1
    
    # 找到所有历史文件（按日期排序）
    history_files = sorted(memory_dir.glob('2026-*.md'))
    # 排除 .optimized.md 文件
    history_files = [f for f in history_files if '.optimized' not in f.name]
    
    if not history_files:
        print("❌ 未找到历史记忆文件")
        return 1
    
    print(f"📂 找到 {len(history_files)} 个历史文件")
    print(f"📅 日期范围: {history_files[0].stem} ~ {history_files[-1].stem}")
    
    # 只取最近 N 天
    target_files = history_files[-days:] if len(history_files) > days else history_files
    print(f"🎯 目标回填: {len(target_files)} 个文件（最近 {days} 天）")
    
    if dry_run:
        print("\n🔍 DRY RUN 模式，不实际写入数据库")
        total_turns = 0
        for file in target_files:
            content = file.read_text(encoding='utf-8')
            turns = parse_markdown_to_turns(content, file.name)
            total_turns += len(turns)
            print(f"  - {file.name}: {len(turns)//2} 对话轮次 ({len(turns)} chunks)")
        print(f"\n📊 预计导入: {total_turns} 个 chunks")
        return 0
    
    # 实际写入
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 检查是否已有历史数据
    cursor.execute("SELECT COUNT(*) FROM chunks WHERE session_key LIKE 'backfill:%'")
    existing_count = cursor.fetchone()[0]
    
    if existing_count > 0:
        print(f"⚠️  数据库中已有 {existing_count} 条回填记忆")
        response = input("是否继续导入（可能重复）？[y/N] ")
        if response.lower() != 'y':
            print("❌ 用户取消")
            conn.close()
            return 1
    
    imported = 0
    skipped = 0
    
    for file in target_files:
        try:
            content = file.read_text(encoding='utf-8')
            turns = parse_markdown_to_turns(content, file.name)
            
            if not turns:
                print(f"⚠️  {file.name}: 无有效内容")
                continue
            
            # 提取日期作为 created_at（转为毫秒时间戳）
            date_str = file.stem  # 2026-04-30
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            timestamp_ms = int(dt.timestamp() * 1000)
            
            # 为这个文件创建一个 session
            session_key = f"backfill:general-agent:{date_str}"
            
            for turn in turns:
                chunk_id = generate_id()
                hash_val = content_hash(turn['content'])
                
                # 检查是否已存在（基于内容哈希）
                cursor.execute(
                    "SELECT COUNT(*) FROM chunks WHERE content_hash = ? AND session_key = ?",
                    (hash_val, session_key)
                )
                if cursor.fetchone()[0] > 0:
                    skipped += 1
                    continue
                
                # 插入新记录
                cursor.execute('''
                    INSERT INTO chunks (
                        id, session_key, turn_id, seq, role, content,
                        kind, summary, created_at, updated_at,
                        content_hash, owner
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    chunk_id,
                    session_key,
                    turn['turn_id'],
                    turn['seq'],
                    turn['role'],
                    turn['content'],
                    'paragraph',
                    turn['summary'],
                    timestamp_ms,
                    timestamp_ms,
                    hash_val,
                    'agent:general-agent:main'
                ))
                imported += 1
            
            print(f"✅ {file.name}: {len(turns)//2} 对话轮次")
            
        except Exception as e:
            print(f"❌ {file.name}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    conn.commit()
    conn.close()
    
    print(f"\n📊 回填完成:")
    print(f"  - 导入: {imported} chunks")
    print(f"  - 跳过: {skipped} chunks（重复）")
    
    # 验证结果
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM chunks")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT MIN(created_at), MAX(created_at) FROM chunks")
    earliest, latest = cursor.fetchone()
    cursor.execute("SELECT COUNT(DISTINCT session_key) FROM chunks")
    sessions = cursor.fetchone()[0]
    conn.close()
    
    print(f"\n✅ 数据库状态:")
    print(f"  - 总 chunks: {total}")
    print(f"  - 总 sessions: {sessions}")
    print(f"  - 时间范围: {datetime.fromtimestamp(earliest/1000)} ~ {datetime.fromtimestamp(latest/1000)}")
    
    return 0

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='MemOS Local 历史数据回填')
    parser.add_argument('--days', type=int, default=30, help='回填天数（默认30天）')
    parser.add_argument('--dry-run', action='store_true', help='仅预览，不实际写入')
    args = parser.parse_args()
    
    sys.exit(backfill_history(days=args.days, dry_run=args.dry_run))
