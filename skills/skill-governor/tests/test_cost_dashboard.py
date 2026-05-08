#!/usr/bin/env python3
"""
Cost Dashboard 单元测试
"""

import sys
import json
from pathlib import Path
from datetime import datetime, timedelta

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from visualization.cost_dashboard import CostDashboard, CostRecord, CostSummary


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def run_test(self, test_func, test_name):
        try:
            test_func()
            self.passed += 1
            print(f"✓ {test_name}")
        except AssertionError as e:
            self.failed += 1
            self.errors.append((test_name, str(e)))
            print(f"✗ {test_name}: {e}")
        except Exception as e:
            self.failed += 1
            self.errors.append((test_name, str(e)))
            print(f"✗ {test_name}: {e}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"测试结果: {self.passed}/{total} 通过")
        if self.errors:
            print(f"\n失败的测试:")
            for name, error in self.errors:
                print(f"  - {name}: {error}")
        print(f"{'='*60}")
        return self.failed == 0


def test_create_dashboard():
    """测试创建仪表盘"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    assert dashboard.data_dir.exists()
    assert len(dashboard.records) == 0


def test_add_record():
    """测试添加记录"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    record = dashboard.add_record(
        model="sixmq/gpt-5.4-mini",
        input_tokens=1000,
        output_tokens=500,
        task_id="test_task"
    )
    
    assert record.model == "sixmq/gpt-5.4-mini"
    assert record.input_tokens == 1000
    assert record.output_tokens == 500
    assert record.total_cost > 0


def test_calculate_summary():
    """测试计算汇总"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    # 添加多条记录
    dashboard.add_record("sixmq/gpt-5.4-mini", 1000, 500)
    dashboard.add_record("codexapis/gpt-5.4", 2000, 1000)
    dashboard.add_record("sixmq/gpt-5.4-mini", 1500, 750)
    
    summary = dashboard.calculate_summary()
    
    assert summary.total_calls == 3
    assert summary.total_tokens > 0
    assert summary.total_cost > 0
    assert len(summary.by_model) == 2


def test_filter_by_model():
    """测试按模型筛选"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    dashboard.add_record("sixmq/gpt-5.4-mini", 1000, 500)
    dashboard.add_record("codexapis/gpt-5.4", 2000, 1000)
    dashboard.add_record("sixmq/gpt-5.4-mini", 1500, 750)
    
    filtered = dashboard.filter_records(model="sixmq/gpt-5.4-mini")
    
    assert len(filtered) == 2
    assert all(r.model == "sixmq/gpt-5.4-mini" for r in filtered)


def test_filter_by_time_range():
    """测试按时间范围筛选"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    # 添加今天的记录
    dashboard.add_record("sixmq/gpt-5.4-mini", 1000, 500)
    
    filtered = dashboard.filter_records(time_range="today")
    
    assert len(filtered) >= 1


def test_compare_optimization():
    """测试对比优化"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    # 优化前（使用昂贵模型）
    before = []
    for _ in range(3):
        record = dashboard.add_record("ccvibe/claude-opus-4-6", 5000, 2000)
        before.append(record)
    
    # 优化后（使用便宜模型）
    after = []
    for _ in range(3):
        record = dashboard.add_record("sixmq/gpt-5.4-mini", 5000, 2000)
        after.append(record)
    
    comparison = dashboard.compare_optimization(before, after)
    
    assert comparison["savings"]["cost"] > 0
    assert comparison["savings"]["percent"] > 0


def test_export_json():
    """测试导出 JSON"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    dashboard.add_record("sixmq/gpt-5.4-mini", 1000, 500)
    dashboard.add_record("codexapis/gpt-5.4", 2000, 1000)
    
    output_path = Path("/tmp/cost_report.json")
    dashboard.export_report(output_path, format="json")
    
    assert output_path.exists()
    
    # 验证 JSON 格式
    with open(output_path, 'r') as f:
        data = json.load(f)
        assert "summary" in data
        assert "records" in data


def test_export_html():
    """测试导出 HTML"""
    dashboard = CostDashboard(data_dir=Path("/tmp/cost_test"))
    
    dashboard.add_record("sixmq/gpt-5.4-mini", 1000, 500)
    dashboard.add_record("codexapis/gpt-5.4", 2000, 1000)
    
    output_path = Path("/tmp/cost_report.html")
    dashboard.export_report(output_path, format="html")
    
    assert output_path.exists()
    
    # 验证 HTML 内容
    with open(output_path, 'r') as f:
        html = f.read()
        assert "<html>" in html
        assert "成本仪表盘" in html


def main():
    """运行所有测试"""
    runner = TestRunner()
    
    tests = [
        (test_create_dashboard, "创建仪表盘"),
        (test_add_record, "添加记录"),
        (test_calculate_summary, "计算汇总"),
        (test_filter_by_model, "按模型筛选"),
        (test_filter_by_time_range, "按时间范围筛选"),
        (test_compare_optimization, "对比优化"),
        (test_export_json, "导出 JSON"),
        (test_export_html, "导出 HTML"),
    ]
    
    print("=" * 60)
    print("Cost Dashboard 单元测试")
    print("=" * 60)
    
    for test_func, test_name in tests:
        runner.run_test(test_func, test_name)
    
    success = runner.summary()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
