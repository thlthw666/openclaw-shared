#!/usr/bin/env python3
"""
技能状态追踪器

记录每次技能使用的成功/失败，更新技能状态文件
"""

import json
import sys
import os
from datetime import datetime
from pathlib import Path

SKILL_STATUS_DIR = Path("/root/.openclaw/skills")
METRICS_FILE = Path("/root/.openclaw/shared-memory/rule-enforcement/metrics.json")

def update_skill_status(skill_name: str, success: bool, details: str = ""):
    """更新技能状态"""
    status_file = SKILL_STATUS_DIR / skill_name / "status.md"
    
    if not status_file.exists():
        print(f"⚠️ 状态文件不存在: {status_file}")
        return False
    
    # 读取现有内容
    content = status_file.read_text()
    
    # 添加新记录
    today = datetime.now().strftime("%Y-%m-%d")
    status = "✅" if success else "❌"
    record = f"| {today} | {status} | {details} |\n"
    
    # 在统计表后插入新记录
    if "## 使用记录" in content:
        lines = content.split("\n")
        insert_idx = None
        for i, line in enumerate(lines):
            if line.startswith("| 日期"):
                insert_idx = i + 1
                break
        
        if insert_idx:
            lines.insert(insert_idx, record)
            content = "\n".join(lines)
    
    status_file.write_text(content)
    print(f"✅ 已更新 {skill_name} 状态: {status}")
    return True

def main():
    if len(sys.argv) < 3:
        print("用法: python3 skill_tracker.py <skill-name> <success|false> [details]")
        print("示例: python3 skill_tracker.py wechat-reader success Node.js版本成功")
        print("示例: python3 skill_tracker.py wechat-reader false 微信验证码拦截")
        sys.exit(1)
    
    skill_name = sys.argv[1]
    success = sys.argv[2].lower() == "success"
    details = " ".join(sys.argv[3:]) if len(sys.argv) > 3 else ""
    
    update_skill_status(skill_name, success, details)

if __name__ == "__main__":
    main()
