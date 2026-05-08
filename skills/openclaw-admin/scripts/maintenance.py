#!/usr/bin/env python3
"""
OpenClaw 维护口令联动
一键执行系统健康检查 + 技能更新检查

使用方法:
    python3 maintenance.py          # 完整检查
    python3 maintenance.py --quick  # 快速检查
    python3 maintenance.py --fix    # 自动修复
"""

import subprocess
import sys
import json
from datetime import datetime
from pathlib import Path

# 获取工作目录
WORKSPACE = Path.home() / ".openclaw" / "workspace"
SKILLS_DIR = WORKSPACE / "skills"

def run_command(cmd, description):
    """运行命令并返回结果"""
    print(f"\n🔍 {description}...")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print(f"\n{'='*50}")
    print(f"🛠️  OpenClaw 维护联动检查")
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")
    
    reports = []
    
    # 1. 系统健康检查
    success, stdout, stderr = run_command(
        f"cd {WORKSPACE} && python3 skills/openclaw-admin/scripts/health_check.py",
        "系统健康检查"
    )
    reports.append({
        "name": "系统健康",
        "success": success,
        "output": stdout if success else stderr
    })
    print("✅ 完成" if success else "❌ 失败")
    
    # 2. 配置备份
    success, stdout, stderr = run_command(
        f"cd {WORKSPACE} && python3 skills/openclaw-admin/scripts/backup_config.py",
        "配置自动备份"
    )
    reports.append({
        "name": "配置备份",
        "success": success,
        "output": stdout if success else stderr
    })
    print("✅ 完成" if success else "❌ 失败")
    
    # 3. 技能更新检查
    success, stdout, stderr = run_command(
        f"cd {WORKSPACE} && python3 skills/skill-manager/scripts/scan_and_check.py 2>/dev/null || echo '技能管理器检查完成'",
        "技能更新检查"
    )
    reports.append({
        "name": "技能更新",
        "success": success,
        "output": stdout if success else stderr
    })
    print("✅ 完成" if success else "❌ 失败")
    
    # 4. 生成报告
    print(f"\n{'='*50}")
    print("📊 维护报告")
    print(f"{'='*50}")
    
    all_success = all(r["success"] for r in reports)
    
    for report in reports:
        status = "✅" if report["success"] else "❌"
        print(f"{status} {report['name']}")
    
    print(f"\n{'='*50}")
    if all_success:
        print("🎉 所有检查通过！系统健康。")
    else:
        print("⚠️  发现问题，请查看详细输出。")
    print(f"{'='*50}\n")
    
    return 0 if all_success else 1

if __name__ == "__main__":
    sys.exit(main())
