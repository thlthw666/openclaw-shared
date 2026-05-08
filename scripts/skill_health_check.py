#!/usr/bin/env python3
"""
技能健康自查脚本
用途：检测技能依赖误报、技能图谱不一致、技能文件损坏等问题
触发：技能清理后、每日维护时、手动调用
"""

import os
import json
import subprocess
import sys
from pathlib import Path

def run_command(cmd):
    """执行命令并返回输出"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout, result.stderr, result.returncode

def check_skill_files():
    """检查技能文件完整性"""
    skills_dir = Path.home() / ".openclaw" / "skills"
    issues = []
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            issues.append(f"❌ {skill_dir.name}: 缺少 SKILL.md")
            continue
        
        # 检查 SKILL.md 是否有 metadata
        with open(skill_md) as f:
            content = f.read()
            if 'metadata:' not in content and 'openclaw:' not in content:
                issues.append(f"⚠️ {skill_dir.name}: SKILL.md 缺少 metadata")
    
    return issues

def check_dependency_misreports():
    """检查依赖误报"""
    stdout, stderr, code = run_command("openclaw skills check 2>&1")
    
    misreports = []
    current_skill = None
    current_missing = []
    
    for line in stdout.split('\n'):
        if line.startswith('📦 '):
            if current_skill and current_missing:
                # 检查是否是已知误报
                if is_known_misreport(current_skill, current_missing):
                    misreports.append({
                        'skill': current_skill,
                        'missing': current_missing
                    })
            current_skill = line.replace('📦 ', '').strip()
            current_missing = []
        elif 'Missing requirements:' in line:
            continue
        elif line.strip() and (line.strip().startswith('🔐') or 
                               line.strip().startswith('📝') or 
                               line.strip().startswith('⏰')):
            current_missing.append(line.strip())
    
    if current_skill and current_missing:
        if is_known_misreport(current_skill, current_missing):
            misreports.append({
                'skill': current_skill,
                'missing': current_missing
            })
    
    return misreports

def is_known_misreport(skill_name, missing_deps):
    """判断是否是已知误报"""
    # wechat-reader 只需要 browser，不需要 1password/apple-notes/apple-reminders
    if skill_name == 'wechat-reader':
        for dep in missing_deps:
            if '1password' in dep or 'apple-notes' in dep or 'apple-reminders' in dep:
                return True
    
    # 可以添加更多已知误报规则
    return False

def check_skill_search_index():
    """检查 skill_search 索引是否完整"""
    stdout, stderr, code = run_command("python3 ~/.openclaw/scripts/skill_search.py 'test' 2>&1")
    
    if code != 0:
        return [f"❌ skill_search 脚本执行失败: {stderr}"]
    
    # 检查是否有结果
    if not stdout.strip():
        return ["⚠️ skill_search 返回空结果，索引可能损坏"]
    
    return []

def generate_report(file_issues, misreports, index_issues):
    """生成检查报告"""
    report = []
    report.append("# 技能健康自查报告")
    report.append(f"生成时间: {subprocess.check_output(['date']).decode().strip()}")
    report.append("")
    
    # 文件完整性
    report.append("## 1. 文件完整性检查")
    if file_issues:
        report.append(f"发现 {len(file_issues)} 个问题:")
        for issue in file_issues:
            report.append(f"  {issue}")
    else:
        report.append("✅ 所有技能文件完整")
    report.append("")
    
    # 依赖误报
    report.append("## 2. 依赖误报检查")
    if misreports:
        report.append(f"发现 {len(misreports)} 个误报:")
        for mr in misreports:
            report.append(f"  ❌ {mr['skill']}")
            for dep in mr['missing']:
                report.append(f"    {dep}")
    else:
        report.append("✅ 无已知依赖误报")
    report.append("")
    
    # 索引完整性
    report.append("## 3. 索引完整性检查")
    if index_issues:
        for issue in index_issues:
            report.append(f"  {issue}")
    else:
        report.append("✅ skill_search 索引正常")
    report.append("")
    
    # 总结
    total_issues = len(file_issues) + len(misreports) + len(index_issues)
    if total_issues > 0:
        report.append(f"## ⚠️ 总计发现 {total_issues} 个问题")
        report.append("")
        report.append("建议:")
        if misreports:
            report.append("- 依赖误报问题需要向 OpenClaw 官方报告")
        if file_issues:
            report.append("- 文件完整性问题需要手动修复")
        if index_issues:
            report.append("- 索引问题需要重建技能图谱")
    else:
        report.append("## ✅ 所有检查通过")
    
    return '\n'.join(report)

def main():
    print("🔍 开始技能健康自查...")
    
    # 执行检查
    file_issues = check_skill_files()
    misreports = check_dependency_misreports()
    index_issues = check_skill_search_index()
    
    # 生成报告
    report = generate_report(file_issues, misreports, index_issues)
    
    # 输出报告
    print(report)
    
    # 保存报告
    report_path = Path.home() / ".openclaw" / "workspace-general-agent" / "memory" / "skill-health-check.md"
    with open(report_path, 'w') as f:
        f.write(report)
    
    print(f"\n📄 报告已保存: {report_path}")
    
    # 返回状态码
    total_issues = len(file_issues) + len(misreports) + len(index_issues)
    sys.exit(0 if total_issues == 0 else 1)

if __name__ == '__main__':
    main()
