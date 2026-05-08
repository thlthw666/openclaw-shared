#!/usr/bin/env python3
"""
技能使用日志记录器

功能：
1. 记录每次技能调用（时间、技能名、上下文）
2. 统计共同使用频率
3. 更新 evolution.json 中的 co_usage 字段

使用方式：
1. 在 trajectory_logger.py 中集成
2. 每次技能调用时自动记录
3. 定期统计共同使用频率
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict

# 日志文件路径
USAGE_LOG_FILE = Path.home() / ".openclaw" / "logs" / "skill-usage.jsonl"
SKILLS_DIR = Path.home() / ".openclaw" / "skills"

def log_skill_usage(skill_name: str, context: Dict = None):
    """记录技能使用"""
    USAGE_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "skill": skill_name,
        "context": context or {}
    }
    
    with open(USAGE_LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')

def parse_usage_log() -> List[Dict]:
    """解析使用日志"""
    if not USAGE_LOG_FILE.exists():
        return []
    
    logs = []
    with open(USAGE_LOG_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                logs.append(json.loads(line))
    
    return logs

def calculate_co_usage(window_minutes: int = 60) -> Dict[str, Dict[str, int]]:
    """
    计算共同使用频率
    
    算法：
    1. 读取所有使用日志
    2. 按时间窗口（默认 60 分钟）分组
    3. 统计同一窗口内共同出现的技能对
    4. 返回共同使用频率矩阵
    """
    logs = parse_usage_log()
    
    if not logs:
        return {}
    
    # 按时间排序
    logs.sort(key=lambda x: x['timestamp'])
    
    # 时间窗口分组
    windows = []
    current_window = []
    window_start = None
    
    for log in logs:
        timestamp = datetime.fromisoformat(log['timestamp'])
        
        if window_start is None:
            window_start = timestamp
            current_window.append(log['skill'])
        else:
            # 检查是否在同一窗口内
            delta = (timestamp - window_start).total_seconds() / 60
            
            if delta <= window_minutes:
                current_window.append(log['skill'])
            else:
                # 保存当前窗口，开始新窗口
                if len(current_window) > 1:
                    windows.append(current_window)
                
                window_start = timestamp
                current_window = [log['skill']]
    
    # 保存最后一个窗口
    if len(current_window) > 1:
        windows.append(current_window)
    
    # 统计共同使用频率
    co_usage = defaultdict(lambda: defaultdict(int))
    
    for window in windows:
        # 去重
        unique_skills = list(set(window))
        
        # 统计所有技能对
        for i in range(len(unique_skills)):
            for j in range(i + 1, len(unique_skills)):
                skill_a = unique_skills[i]
                skill_b = unique_skills[j]
                
                co_usage[skill_a][skill_b] += 1
                co_usage[skill_b][skill_a] += 1
    
    # 转换为普通字典
    return {k: dict(v) for k, v in co_usage.items()}

def update_evolution_files():
    """更新所有技能的 evolution.json"""
    co_usage = calculate_co_usage()
    
    updated_count = 0
    
    for skill_dir in SKILLS_DIR.iterdir():
        if not skill_dir.is_dir():
            continue
        
        evolution_file = skill_dir / "evolution.json"
        
        if not evolution_file.exists():
            continue
        
        # 读取现有数据
        with open(evolution_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 更新 co_usage
        skill_name = skill_dir.name
        if skill_name in co_usage:
            data['co_usage'] = co_usage[skill_name]
            
            # 写回文件
            with open(evolution_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            updated_count += 1
    
    return updated_count, co_usage

def get_top_co_used_skills(skill_name: str, top_n: int = 5) -> List[Tuple[str, int]]:
    """获取与指定技能最常共同使用的技能"""
    evolution_file = SKILLS_DIR / skill_name / "evolution.json"
    
    if not evolution_file.exists():
        return []
    
    with open(evolution_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    co_usage = data.get('co_usage', {})
    
    # 按频率排序
    sorted_skills = sorted(co_usage.items(), key=lambda x: x[1], reverse=True)
    
    return sorted_skills[:top_n]

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="技能使用日志记录器")
    parser.add_argument("--log", help="记录技能使用")
    parser.add_argument("--stats", action="store_true", help="显示统计信息")
    parser.add_argument("--update", action="store_true", help="更新 evolution.json")
    parser.add_argument("--top", help="显示与指定技能最常共同使用的技能")
    parser.add_argument("--window", type=int, default=60, help="时间窗口（分钟）")
    
    args = parser.parse_args()
    
    if args.log:
        log_skill_usage(args.log)
        print(f"✅ 已记录技能使用: {args.log}")
    
    elif args.stats:
        logs = parse_usage_log()
        print(f"📊 技能使用统计\n")
        print(f"总调用次数: {len(logs)}")
        
        if logs:
            # 统计每个技能的使用次数
            skill_counts = defaultdict(int)
            for log in logs:
                skill_counts[log['skill']] += 1
            
            print(f"\n**使用频率 Top 10**:")
            for skill, count in sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                print(f"  {skill}: {count} 次")
            
            # 计算共同使用频率
            co_usage = calculate_co_usage(args.window)
            print(f"\n**共同使用频率 Top 10**:")
            
            all_pairs = []
            for skill_a, related in co_usage.items():
                for skill_b, count in related.items():
                    if skill_a < skill_b:  # 避免重复
                        all_pairs.append((skill_a, skill_b, count))
            
            for skill_a, skill_b, count in sorted(all_pairs, key=lambda x: x[2], reverse=True)[:10]:
                print(f"  {skill_a} + {skill_b}: {count} 次")
    
    elif args.update:
        print("🔄 更新 evolution.json...")
        updated_count, co_usage = update_evolution_files()
        print(f"✅ 已更新 {updated_count} 个技能")
        print(f"📊 共同使用关系: {sum(len(v) for v in co_usage.values())} 条")
    
    elif args.top:
        top_skills = get_top_co_used_skills(args.top)
        
        if not top_skills:
            print(f"❌ 未找到技能: {args.top}")
        else:
            print(f"📊 与 {args.top} 最常共同使用的技能:\n")
            for skill, count in top_skills:
                print(f"  {skill}: {count} 次")
    
    else:
        parser.print_help()
