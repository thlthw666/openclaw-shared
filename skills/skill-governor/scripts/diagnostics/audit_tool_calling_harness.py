#!/usr/bin/env python3
"""
OpenClaw 工具调用 Harness 自查脚本
检查当前实现中的潜在问题
"""

import os
import json
import re
from pathlib import Path
from datetime import datetime

# OpenClaw 源码路径
OPENCLAW_ROOT = Path("/usr/lib/node_modules/openclaw")

# 检查项
CHECKS = {
    "json_schema_validation": {
        "name": "JSON Schema 验证机制",
        "files": ["dist/tools/*.js", "dist/agent/*.js"],
        "patterns": [
            r"validateSchema",
            r"ajv\.validate",
            r"jsonschema",
            r"schema.*validate"
        ]
    },
    "optional_field_handling": {
        "name": "Optional 字段处理",
        "files": ["dist/tools/*.js"],
        "patterns": [
            r"optional.*null",
            r"undefined.*delete",
            r"hasOwnProperty",
            r"field.*required"
        ]
    },
    "array_type_handling": {
        "name": "数组类型处理",
        "files": ["dist/tools/*.js"],
        "patterns": [
            r"Array\.isArray",
            r"type.*array",
            r"\.map\(",
            r"\.filter\("
        ]
    },
    "error_recovery": {
        "name": "错误恢复机制",
        "files": ["dist/tools/*.js", "dist/agent/*.js"],
        "patterns": [
            r"catch.*repair",
            r"fallback",
            r"retry",
            r"recover"
        ]
    },
    "multi_turn_support": {
        "name": "多轮工具调用支持",
        "files": ["dist/agent/*.js"],
        "patterns": [
            r"tool.*history",
            r"previous.*call",
            r"conversation.*state",
            r"multi.*turn"
        ]
    },
    "model_adaptation": {
        "name": "模型格式适配",
        "files": ["dist/models/*.js", "dist/providers/*.js"],
        "patterns": [
            r"format.*tool",
            r"provider.*specific",
            r"model.*adapter",
            r"transform.*schema"
        ]
    }
}

def find_files(pattern):
    """查找匹配的文件"""
    files = []
    for root, dirs, filenames in os.walk(OPENCLAW_ROOT):
        for filename in filenames:
            if pattern.endswith("*.js") and filename.endswith(".js"):
                files.append(Path(root) / filename)
    return files

def search_pattern(file_path, patterns):
    """在文件中搜索模式"""
    matches = []
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            for pattern in patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    matches.append(pattern)
    except Exception as e:
        pass
    return matches

def audit_check(check_name, check_config):
    """执行单个检查"""
    print(f"\n{'='*60}")
    print(f"检查: {check_config['name']}")
    print(f"{'='*60}")
    
    results = {
        "check": check_name,
        "name": check_config['name'],
        "files_checked": 0,
        "patterns_found": [],
        "files_with_matches": [],
        "status": "unknown"
    }
    
    # 查找文件
    all_files = []
    for file_pattern in check_config['files']:
        all_files.extend(find_files(file_pattern))
    
    results['files_checked'] = len(all_files)
    print(f"检查文件数: {len(all_files)}")
    
    # 搜索模式
    for file_path in all_files:
        matches = search_pattern(file_path, check_config['patterns'])
        if matches:
            results['patterns_found'].extend(matches)
            results['files_with_matches'].append(str(file_path.relative_to(OPENCLAW_ROOT)))
    
    # 判断状态
    if len(results['patterns_found']) > 0:
        results['status'] = "found"
        print(f"✅ 发现相关实现: {len(results['patterns_found'])} 个模式")
    else:
        results['status'] = "missing"
        print(f"⚠️  未发现相关实现")
    
    return results

def generate_report(audit_results):
    """生成审计报告"""
    report = f"""# OpenClaw 工具调用 Harness 审计报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**审计范围**: {OPENCLAW_ROOT}

---

## 📊 审计摘要

"""
    
    # 统计
    total_checks = len(audit_results)
    found_checks = sum(1 for r in audit_results if r['status'] == 'found')
    missing_checks = total_checks - found_checks
    
    report += f"- **总检查项**: {total_checks}\n"
    report += f"- **发现实现**: {found_checks} ({found_checks/total_checks*100:.1f}%)\n"
    report += f"- **缺失实现**: {missing_checks} ({missing_checks/total_checks*100:.1f}%)\n\n"
    
    report += "---\n\n## 🔍 详细检查结果\n\n"
    
    for result in audit_results:
        status_icon = "✅" if result['status'] == 'found' else "⚠️"
        report += f"### {status_icon} {result['name']}\n\n"
        report += f"**状态**: {result['status']}\n"
        report += f"**检查文件数**: {result['files_checked']}\n"
        
        if result['patterns_found']:
            report += f"**发现模式**: {len(result['patterns_found'])} 个\n"
            report += f"**匹配文件**: {len(result['files_with_matches'])} 个\n\n"
            report += "**示例文件**:\n"
            for file in result['files_with_matches'][:3]:
                report += f"- `{file}`\n"
        else:
            report += "\n**⚠️ 未发现相关实现，可能存在以下问题**:\n"
            if result['check'] == 'json_schema_validation':
                report += "- 缺少完整的 JSON Schema 验证\n"
                report += "- 可能导致格式错误未被及时发现\n"
            elif result['check'] == 'optional_field_handling':
                report += "- Optional 字段可能传 null 而非省略\n"
                report += "- 这是文章提到的第 1 类典型错误\n"
            elif result['check'] == 'array_type_handling':
                report += "- 数组类型处理可能不完整\n"
                report += "- 可能导致字符串/空对象误传为数组 (第 2-4 类错误)\n"
            elif result['check'] == 'error_recovery':
                report += "- 缺少 validate-then-repair 机制\n"
                report += "- 工具调用失败后可能直接报错，无法自动修复\n"
            elif result['check'] == 'multi_turn_support':
                report += "- 多轮工具调用支持可能不完整\n"
                report += "- 参考 Fireworks 的发现: DeepSeek 在多轮调用上表现一般\n"
            elif result['check'] == 'model_adaptation':
                report += "- 不同模型的格式适配可能不完整\n"
                report += "- 参考 SambaNova: 同一模型在不同平台表现能差 9 倍\n"
        
        report += "\n---\n\n"
    
    # 建议
    report += "## 💡 改进建议\n\n"
    
    if missing_checks > 0:
        report += "### 高优先级\n\n"
        for result in audit_results:
            if result['status'] == 'missing':
                report += f"1. **{result['name']}**: 建议实现 validate-then-repair 机制\n"
    
    report += "\n### 参考文章核心观点\n\n"
    report += "- **Tool Confusion > Capability Gap**: 模型能力一直都有，关键在格式契约\n"
    report += "- **validate-then-repair > preprocess-then-validate**: 先验证报错，再精准修复\n"
    report += "- **4 类典型错误**: optional 字段、数组类型、空对象、裸字符串\n"
    report += "- **同一模型不同平台**: 成功率能差 9 倍 (35% vs 4%)\n\n"
    
    report += "---\n\n"
    report += "**下一步**: 执行 WO-TC-102 分析历史失败日志\n"
    
    return report

def main():
    print("="*60)
    print("OpenClaw 工具调用 Harness 自查")
    print("="*60)
    
    if not OPENCLAW_ROOT.exists():
        print(f"❌ OpenClaw 源码路径不存在: {OPENCLAW_ROOT}")
        return
    
    print(f"✅ OpenClaw 源码路径: {OPENCLAW_ROOT}")
    
    # 执行所有检查
    audit_results = []
    for check_name, check_config in CHECKS.items():
        result = audit_check(check_name, check_config)
        audit_results.append(result)
    
    # 生成报告
    print("\n" + "="*60)
    print("生成审计报告...")
    print("="*60)
    
    report = generate_report(audit_results)
    
    # 保存报告
    output_dir = Path("/root/.openclaw/skills/skill-governor/reports")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "tool-calling-harness-audit.md"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ 报告已保存: {output_file}")
    
    # 输出 JSON
    json_output = {
        "timestamp": datetime.now().isoformat(),
        "openclaw_root": str(OPENCLAW_ROOT),
        "results": audit_results
    }
    
    print("\n" + "="*60)
    print("JSON 输出:")
    print("="*60)
    print(json.dumps(json_output, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
