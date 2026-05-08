#!/usr/bin/env python3
"""
Cost Dashboard 使用示例

演示：
1. 添加成本记录
2. 查看成本汇总
3. 按模型筛选
4. 按时间范围筛选
5. 对比优化前后
6. 导出报告
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from visualization.cost_dashboard import CostDashboard


def example_1_basic_usage():
    """示例 1：基本使用"""
    print("=" * 60)
    print("示例 1：基本使用")
    print("=" * 60)
    
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_demo"))
    
    # 添加记录
    print("\n添加成本记录...")
    dashboard.add_record("sixmq/gpt-5.4-mini", 1000, 500, task_id="task1")
    dashboard.add_record("codexapis/gpt-5.4", 2000, 1000, task_id="task2")
    dashboard.add_record("ccvibe/claude-opus-4-6", 5000, 2000, task_id="task3")
    
    # 查看汇总
    summary = dashboard.calculate_summary()
    print(f"\n总成本: ${summary.total_cost:.4f}")
    print(f"总 Token 数: {summary.total_tokens:,}")
    print(f"总调用次数: {summary.total_calls}")
    
    print("\n按模型统计:")
    for model, stats in summary.by_model.items():
        print(f"  {model}:")
        print(f"    成本: ${stats['cost']:.4f}")
        print(f"    Token: {stats['tokens']:,}")
        print(f"    调用: {stats['calls']}")
    print()


def example_2_filter_by_model():
    """示例 2：按模型筛选"""
    print("=" * 60)
    print("示例 2：按模型筛选")
    print("=" * 60)
    
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_demo"))
    
    # 筛选特定模型
    model = "sixmq/gpt-5.4-mini"
    records = dashboard.filter_records(model=model)
    
    print(f"\n模型 {model} 的记录:")
    print(f"  记录数: {len(records)}")
    
    if records:
        summary = dashboard.calculate_summary(records)
        print(f"  总成本: ${summary.total_cost:.4f}")
        print(f"  总 Token: {summary.total_tokens:,}")
    print()


def example_3_filter_by_time():
    """示例 3：按时间范围筛选"""
    print("=" * 60)
    print("示例 3：按时间范围筛选")
    print("=" * 60)
    
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_demo"))
    
    # 今天的记录
    today_records = dashboard.filter_records(time_range="today")
    print(f"\n今天的记录: {len(today_records)} 条")
    
    if today_records:
        summary = dashboard.calculate_summary(today_records)
        print(f"  总成本: ${summary.total_cost:.4f}")
    
    # 本周的记录
    week_records = dashboard.filter_records(time_range="week")
    print(f"\n本周的记录: {len(week_records)} 条")
    
    if week_records:
        summary = dashboard.calculate_summary(week_records)
        print(f"  总成本: ${summary.total_cost:.4f}")
    print()


def example_4_compare_optimization():
    """示例 4：对比优化前后"""
    print("=" * 60)
    print("示例 4：对比优化前后")
    print("=" * 60)
    
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_demo"))
    
    # 模拟优化前（使用昂贵模型）
    print("\n优化前（使用 Claude Opus）:")
    before = []
    for i in range(5):
        record = dashboard.add_record(
            "ccvibe/claude-opus-4-6",
            5000,
            2000,
            task_id=f"before_{i}"
        )
        before.append(record)
    
    before_summary = dashboard.calculate_summary(before)
    print(f"  成本: ${before_summary.total_cost:.4f}")
    print(f"  Token: {before_summary.total_tokens:,}")
    
    # 模拟优化后（使用便宜模型）
    print("\n优化后（使用 GPT-5.4-mini）:")
    after = []
    for i in range(5):
        record = dashboard.add_record(
            "sixmq/gpt-5.4-mini",
            5000,
            2000,
            task_id=f"after_{i}"
        )
        after.append(record)
    
    after_summary = dashboard.calculate_summary(after)
    print(f"  成本: ${after_summary.total_cost:.4f}")
    print(f"  Token: {after_summary.total_tokens:,}")
    
    # 对比
    comparison = dashboard.compare_optimization(before, after)
    print(f"\n节省:")
    print(f"  成本: ${comparison['savings']['cost']:.4f}")
    print(f"  百分比: {comparison['savings']['percent']:.1f}%")
    print()


def example_5_export_reports():
    """示例 5：导出报告"""
    print("=" * 60)
    print("示例 5：导出报告")
    print("=" * 60)
    
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_demo"))
    
    # 导出 JSON
    json_path = Path("/tmp/cost_report.json")
    dashboard.export_report(json_path, format="json")
    print(f"\nJSON 报告已导出: {json_path}")
    print(f"  文件大小: {json_path.stat().st_size} 字节")
    
    # 导出 HTML
    html_path = Path("/tmp/cost_report.html")
    dashboard.export_report(html_path, format="html")
    print(f"\nHTML 报告已导出: {html_path}")
    print(f"  文件大小: {html_path.stat().st_size} 字节")
    print(f"  可在浏览器中打开: file://{html_path}")
    print()


def example_6_daily_summary():
    """示例 6：每日成本汇总"""
    print("=" * 60)
    print("示例 6：每日成本汇总")
    print("=" * 60)
    
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_demo"))
    
    summary = dashboard.calculate_summary()
    
    print("\n按日期统计:")
    for date, cost in sorted(summary.by_date.items()):
        print(f"  {date}: ${cost:.4f}")
    print()


def main():
    """运行所有示例"""
    examples = [
        example_1_basic_usage,
        example_2_filter_by_model,
        example_3_filter_by_time,
        example_4_compare_optimization,
        example_5_export_reports,
        example_6_daily_summary
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"示例执行失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("=" * 60)
    print("所有示例执行完成")
    print("=" * 60)
    print("\n提示: 运行以下命令启动 Web 仪表盘:")
    print("  python3 scripts.v2/visualization/cost_dashboard.py --data-dir /tmp/cost_demo")


if __name__ == "__main__":
    main()
