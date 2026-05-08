#!/usr/bin/env python3
"""
工具调用失败日志分析脚本
从历史日志中提取失败案例并分类
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# 日志目录
LOGS_DIR = Path("/root/.openclaw/logs")

# 4 类典型错误模式
ERROR_PATTERNS = {
    "optional_null": {
        "name": "Optional 字段传 null",
        "patterns": [
            r"optional.*null",
            r"expected.*undefined.*got.*null",
            r"null.*not.*allowed",
        ]
    },
    "array_string": {
        "name": "数组类型收到字符串",
        "patterns": [
            r"expected.*array.*got.*string",
            r"type.*array.*received.*string",
            r"must.*be.*array",
        ]
    },
    "array_empty_object": {
        "name": "数组类型收到空对象",
        "patterns": [
            r"expected.*array.*got.*object",
            r"expected.*array.*got.*\{\}",
        ]
    },
    "array_bare_string": {
        "name": "数组类型收到裸字符串",
        "patterns": [
            r"expected.*\[.*\].*got.*string",
            r"array.*format.*invalid",
        ]
    },
    "parameter_error": {
        "name": "参数错误",
        "patterns": [
            r"missing.*required.*parameter",
            r"invalid.*parameter",
            r"parameter.*validation.*failed",
        ]
    },
    "timeout": {
        "name": "超时",
        "patterns": [
            r"timeout",
            r"timed.*out",
            r"execution.*exceeded",
        ]
    },
    "model_chain_fault": {
        "name": "模型链故障",
        "patterns": [
            r"401.*Unauthorized",
            r"Invalid.*token",
            r"model.*unavailable",
            r"provider.*error",
        ]
    }
}

def find_log_files():
    """查找所有日志文件"""
    log_files = []
    if LOGS_DIR.exists():
        for file in LOGS_DIR.rglob("*.log"):
            log_files.append(file)
    return log_files

def extract_tool_failures(log_file):
    """从日志文件中提取工具调用失败案例"""
    failures = []
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
            # 查找工具调用失败的模式
            # 示例: "Tool call failed: ..." 或 "Error in tool execution: ..."
            failure_patterns = [
                r"Tool call failed:.*",
                r"Error in tool execution:.*",
                r"Tool.*error:.*",
                r"Failed to execute tool:.*",
            ]
            
            for pattern in failure_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
                for match in matches:
                    failures.append({
                        "file": str(log_file.relative_to(LOGS_DIR)),
                        "error": match.group(0)
                    })
    
    except Exception as e:
        pass
    
    return failures

def classify_failure(failure):
    """分类失败案例"""
    error_text = failure['error'].lower()
    
    for category, config in ERROR_PATTERNS.items():
        for pattern in config['patterns']:
            if re.search(pattern, error_text, re.IGNORECASE):
                return category
    
    return "other"

def analyze_failures(failures):
    """分析失败案例"""
    classified = defaultdict(list)
    
    for failure in failures:
        category = classify_failure(failure)
        classified[category].append(failure)
    
    return classified

def generate_report(classified_failures, total_failures):
    """生成分析报告"""
    report = f"""# 工具调用失败日志分析报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**分析范围**: {LOGS_DIR}  
**总失败数**: {total_failures}

---

## 📊 失败分类统计

"""
    
    # 按数量排序
    sorted_categories = sorted(
        classified_failures.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )
    
    for category, failures in sorted_categories:
        category_name = ERROR_PATTERNS.get(category, {}).get('name', category)
        count = len(failures)
        percentage = (count / total_failures * 100) if total_failures > 0 else 0
        
        report += f"### {category_name}\n\n"
        report += f"- **数量**: {count} ({percentage:.1f}%)\n"
        report += f"- **类别**: `{category}`\n\n"
        
        if category in ["optional_null", "array_string", "array_empty_object", "array_bare_string"]:
            report += "⚠️ **这是文章提到的 4 类典型错误之一!**\n\n"
        
        # 显示前 3 个示例
        report += "**示例**:\n"
        for i, failure in enumerate(failures[:3], 1):
            report += f"{i}. `{failure['file']}`: {failure['error'][:100]}...\n"
        
        report += "\n---\n\n"
    
    # 总结
    report += "## 💡 分析结论\n\n"
    
    # 检查是否存在 4 类典型错误
    typical_errors = ["optional_null", "array_string", "array_empty_object", "array_bare_string"]
    found_typical = [cat for cat in typical_errors if cat in classified_failures]
    
    if found_typical:
        report += "### ⚠️ 发现文章提到的典型错误\n\n"
        for cat in found_typical:
            count = len(classified_failures[cat])
            report += f"- **{ERROR_PATTERNS[cat]['name']}**: {count} 次\n"
        report += "\n**建议**: 优先实现 validate-then-repair 机制修复这些问题\n\n"
    else:
        report += "### ✅ 未发现文章提到的 4 类典型错误\n\n"
        report += "OpenClaw 的工具调用 harness 在这方面表现良好!\n\n"
    
    # 其他高频错误
    other_high_freq = [
        (cat, len(failures))
        for cat, failures in sorted_categories
        if cat not in typical_errors and len(failures) > 5
    ]
    
    if other_high_freq:
        report += "### 🔍 其他高频错误\n\n"
        for cat, count in other_high_freq[:3]:
            report += f"- **{ERROR_PATTERNS.get(cat, {}).get('name', cat)}**: {count} 次\n"
        report += "\n"
    
    report += "---\n\n"
    report += "**下一步**: 执行 WO-TC-201 建立工具调用质量监控系统\n"
    
    return report

def main():
    print("="*60)
    print("工具调用失败日志分析")
    print("="*60)
    
    if not LOGS_DIR.exists():
        print(f"❌ 日志目录不存在: {LOGS_DIR}")
        return
    
    print(f"✅ 日志目录: {LOGS_DIR}")
    
    # 查找日志文件
    print("\n查找日志文件...")
    log_files = find_log_files()
    print(f"✅ 找到 {len(log_files)} 个日志文件")
    
    # 提取失败案例
    print("\n提取工具调用失败案例...")
    all_failures = []
    for log_file in log_files:
        failures = extract_tool_failures(log_file)
        all_failures.extend(failures)
    
    print(f"✅ 提取到 {len(all_failures)} 个失败案例")
    
    if len(all_failures) == 0:
        print("\n✅ 未发现工具调用失败案例")
        print("这说明 OpenClaw 的工具调用质量很高!")
        
        # 仍然生成报告
        report = f"""# 工具调用失败日志分析报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**分析范围**: {LOGS_DIR}  
**总失败数**: 0

---

## ✅ 分析结论

未发现工具调用失败案例,这说明:
1. OpenClaw 的工具调用 harness 质量很高
2. 或者日志中未记录工具调用失败信息

**建议**:
- 继续执行 WO-TC-201 建立持续监控
- 确保工具调用失败被正确记录到日志

---

**下一步**: 执行 WO-TC-201 建立工具调用质量监控系统
"""
    else:
        # 分类失败案例
        print("\n分类失败案例...")
        classified = analyze_failures(all_failures)
        print(f"✅ 分类完成,共 {len(classified)} 个类别")
        
        # 生成报告
        print("\n生成分析报告...")
        report = generate_report(classified, len(all_failures))
    
    # 保存报告
    output_dir = Path("/root/.openclaw/skills/skill-governor/reports")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "tool-calling-failure-analysis.md"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ 报告已保存: {output_file}")
    
    # 输出 JSON
    json_output = {
        "timestamp": datetime.now().isoformat(),
        "logs_dir": str(LOGS_DIR),
        "total_failures": len(all_failures),
        "classified": {
            cat: len(failures)
            for cat, failures in classified.items()
        } if all_failures else {}
    }
    
    print("\n" + "="*60)
    print("JSON 输出:")
    print("="*60)
    print(json.dumps(json_output, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
