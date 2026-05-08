#!/usr/bin/env python3
"""
Cost Dashboard - 成本仪表盘

功能：
- 实时显示成本（Token 消耗、API 调用次数、总成本）
- 对比优化前后（优化前成本 vs 优化后成本）
- 导出成本报告（HTML/PDF/JSON）
- 支持时间范围筛选（今天/本周/本月/自定义）
- 支持模型筛选（按模型查看成本）
- Web 界面可访问（http://localhost:8080）

边界：
- 只负责成本展示，不负责成本优化
- 只负责成本数据，不负责性能数据
- 只负责仪表盘，不负责成本追踪

激活响应：
- 用户说"查看成本"、"成本仪表盘"、"成本报告"时调用
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import http.server
import socketserver
import threading
import webbrowser

# 模型成本表（每 1M tokens）
MODEL_COSTS = {
    "ccvibe/claude-opus-4-6": {"input": 15.0, "output": 75.0},
    "codexapis/gpt-5.4": {"input": 5.0, "output": 15.0},
    "sixmq/gpt-5.4-mini": {"input": 0.15, "output": 0.6},
    "ai98/gemini-3-flash-preview": {"input": 0.075, "output": 0.3}
}


@dataclass
class CostRecord:
    """成本记录"""
    timestamp: str
    model: str
    input_tokens: int
    output_tokens: int
    input_cost: float
    output_cost: float
    total_cost: float
    task_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CostSummary:
    """成本汇总"""
    total_cost: float
    total_tokens: int
    total_calls: int
    by_model: Dict[str, Dict[str, float]]
    by_date: Dict[str, float]
    optimization_savings: float = 0.0


class CostDashboard:
    """成本仪表盘"""

    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path(__file__).parent.parent.parent / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.cost_file = self.data_dir / "cost_records.jsonl"
        self.records: List[CostRecord] = []
        self.load_records()

    def load_records(self) -> None:
        """加载成本记录"""
        if not self.cost_file.exists():
            return

        with open(self.cost_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    record = CostRecord(**data)
                    self.records.append(record)

    def add_record(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int,
        task_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> CostRecord:
        """添加成本记录"""
        if model not in MODEL_COSTS:
            raise ValueError(f"Unknown model: {model}")

        costs = MODEL_COSTS[model]
        input_cost = (input_tokens * costs["input"]) / 1_000_000
        output_cost = (output_tokens * costs["output"]) / 1_000_000
        total_cost = input_cost + output_cost

        record = CostRecord(
            timestamp=datetime.now().isoformat(),
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_cost=input_cost,
            output_cost=output_cost,
            total_cost=total_cost,
            task_id=task_id,
            metadata=metadata or {}
        )

        self.records.append(record)
        self._save_record(record)
        return record

    def _save_record(self, record: CostRecord) -> None:
        """保存记录到文件"""
        with open(self.cost_file, 'a', encoding='utf-8') as f:
            data = {
                "timestamp": record.timestamp,
                "model": record.model,
                "input_tokens": record.input_tokens,
                "output_tokens": record.output_tokens,
                "input_cost": record.input_cost,
                "output_cost": record.output_cost,
                "total_cost": record.total_cost,
                "task_id": record.task_id,
                "metadata": record.metadata
            }
            f.write(json.dumps(data, ensure_ascii=False) + '\n')

    def filter_records(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        model: Optional[str] = None,
        time_range: Optional[str] = None
    ) -> List[CostRecord]:
        """筛选记录"""
        filtered = self.records

        # 时间范围快捷方式
        if time_range:
            now = datetime.now()
            if time_range == "today":
                start_time = now.replace(hour=0, minute=0, second=0, microsecond=0)
            elif time_range == "week":
                start_time = now - timedelta(days=7)
            elif time_range == "month":
                start_time = now - timedelta(days=30)

        # 按时间筛选
        if start_time:
            filtered = [r for r in filtered if datetime.fromisoformat(r.timestamp) >= start_time]
        if end_time:
            filtered = [r for r in filtered if datetime.fromisoformat(r.timestamp) <= end_time]

        # 按模型筛选
        if model:
            filtered = [r for r in filtered if r.model == model]

        return filtered

    def calculate_summary(
        self,
        records: Optional[List[CostRecord]] = None
    ) -> CostSummary:
        """计算成本汇总"""
        if records is None:
            records = self.records

        total_cost = sum(r.total_cost for r in records)
        total_tokens = sum(r.input_tokens + r.output_tokens for r in records)
        total_calls = len(records)

        # 按模型统计
        by_model = defaultdict(lambda: {"cost": 0.0, "tokens": 0, "calls": 0})
        for r in records:
            by_model[r.model]["cost"] += r.total_cost
            by_model[r.model]["tokens"] += r.input_tokens + r.output_tokens
            by_model[r.model]["calls"] += 1

        # 按日期统计
        by_date = defaultdict(float)
        for r in records:
            date = datetime.fromisoformat(r.timestamp).date().isoformat()
            by_date[date] += r.total_cost

        return CostSummary(
            total_cost=total_cost,
            total_tokens=total_tokens,
            total_calls=total_calls,
            by_model=dict(by_model),
            by_date=dict(by_date)
        )

    def compare_optimization(
        self,
        before_records: List[CostRecord],
        after_records: List[CostRecord]
    ) -> Dict[str, Any]:
        """对比优化前后"""
        before_summary = self.calculate_summary(before_records)
        after_summary = self.calculate_summary(after_records)

        savings = before_summary.total_cost - after_summary.total_cost
        savings_percent = (savings / before_summary.total_cost * 100) if before_summary.total_cost > 0 else 0

        return {
            "before": {
                "cost": before_summary.total_cost,
                "tokens": before_summary.total_tokens,
                "calls": before_summary.total_calls
            },
            "after": {
                "cost": after_summary.total_cost,
                "tokens": after_summary.total_tokens,
                "calls": after_summary.total_calls
            },
            "savings": {
                "cost": savings,
                "percent": savings_percent
            }
        }

    def export_report(
        self,
        output_path: Path,
        format: str = "json",
        records: Optional[List[CostRecord]] = None
    ) -> None:
        """导出成本报告"""
        if records is None:
            records = self.records

        summary = self.calculate_summary(records)

        if format == "json":
            self._export_json(output_path, summary, records)
        elif format == "html":
            self._export_html(output_path, summary, records)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _export_json(
        self,
        output_path: Path,
        summary: CostSummary,
        records: List[CostRecord]
    ) -> None:
        """导出为 JSON"""
        data = {
            "summary": {
                "total_cost": summary.total_cost,
                "total_tokens": summary.total_tokens,
                "total_calls": summary.total_calls,
                "by_model": summary.by_model,
                "by_date": summary.by_date
            },
            "records": [
                {
                    "timestamp": r.timestamp,
                    "model": r.model,
                    "input_tokens": r.input_tokens,
                    "output_tokens": r.output_tokens,
                    "total_cost": r.total_cost,
                    "task_id": r.task_id
                }
                for r in records
            ]
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _export_html(
        self,
        output_path: Path,
        summary: CostSummary,
        records: List[CostRecord]
    ) -> None:
        """导出为 HTML"""
        html = self._generate_html(summary, records)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

    def _generate_html(
        self,
        summary: CostSummary,
        records: List[CostRecord]
    ) -> str:
        """生成 HTML 报告"""
        # 按模型统计表格
        model_rows = ""
        for model, stats in summary.by_model.items():
            model_rows += f"""
            <tr>
                <td>{model}</td>
                <td>${stats['cost']:.4f}</td>
                <td>{stats['tokens']:,}</td>
                <td>{stats['calls']}</td>
            </tr>
            """

        # 最近记录表格
        recent_rows = ""
        for r in records[-20:]:  # 最近 20 条
            recent_rows += f"""
            <tr>
                <td>{r.timestamp[:19]}</td>
                <td>{r.model}</td>
                <td>{r.input_tokens:,}</td>
                <td>{r.output_tokens:,}</td>
                <td>${r.total_cost:.4f}</td>
            </tr>
            """

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>成本仪表盘</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin: 20px 0;
        }}
        .card {{
            background: #f9f9f9;
            padding: 20px;
            border-radius: 4px;
            border-left: 4px solid #4CAF50;
        }}
        .card h3 {{
            margin: 0 0 10px 0;
            color: #666;
            font-size: 14px;
        }}
        .card .value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #4CAF50;
            color: white;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>成本仪表盘</h1>
        
        <div class="summary">
            <div class="card">
                <h3>总成本</h3>
                <div class="value">${summary.total_cost:.2f}</div>
            </div>
            <div class="card">
                <h3>总 Token 数</h3>
                <div class="value">{summary.total_tokens:,}</div>
            </div>
            <div class="card">
                <h3>总调用次数</h3>
                <div class="value">{summary.total_calls}</div>
            </div>
        </div>

        <h2>按模型统计</h2>
        <table>
            <thead>
                <tr>
                    <th>模型</th>
                    <th>成本</th>
                    <th>Token 数</th>
                    <th>调用次数</th>
                </tr>
            </thead>
            <tbody>
                {model_rows}
            </tbody>
        </table>

        <h2>最近记录</h2>
        <table>
            <thead>
                <tr>
                    <th>时间</th>
                    <th>模型</th>
                    <th>输入 Token</th>
                    <th>输出 Token</th>
                    <th>成本</th>
                </tr>
            </thead>
            <tbody>
                {recent_rows}
            </tbody>
        </table>
    </div>
</body>
</html>
        """
        return html

    def start_web_server(self, port: int = 8080, open_browser: bool = True) -> None:
        """启动 Web 服务器"""
        # 生成 HTML
        summary = self.calculate_summary()
        html = self._generate_html(summary, self.records)

        # 保存到临时文件
        temp_html = self.data_dir / "dashboard.html"
        with open(temp_html, 'w', encoding='utf-8') as f:
            f.write(html)

        # 启动服务器
        handler = http.server.SimpleHTTPRequestHandler
        
        class CustomHandler(handler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(self.data_dir), **kwargs)

        with socketserver.TCPServer(("", port), CustomHandler) as httpd:
            url = f"http://localhost:{port}/dashboard.html"
            print(f"成本仪表盘已启动: {url}")
            
            if open_browser:
                threading.Timer(1.0, lambda: webbrowser.open(url)).start()
            
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n服务器已停止")


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="成本仪表盘")
    parser.add_argument("--data-dir", type=Path, help="数据目录")
    parser.add_argument("--port", type=int, default=8080, help="Web 服务器端口")
    parser.add_argument("--export", type=Path, help="导出报告路径")
    parser.add_argument("--format", choices=["json", "html"], default="html", help="导出格式")
    parser.add_argument("--time-range", choices=["today", "week", "month"], help="时间范围")
    parser.add_argument("--model", help="筛选模型")
    
    args = parser.parse_args()
    
    dashboard = CostDashboard(data_dir=args.data_dir)
    
    # 筛选记录
    records = dashboard.filter_records(
        time_range=args.time_range,
        model=args.model
    )
    
    if args.export:
        # 导出报告
        dashboard.export_report(args.export, format=args.format, records=records)
        print(f"报告已导出到: {args.export}")
    else:
        # 启动 Web 服务器
        dashboard.start_web_server(port=args.port)


if __name__ == "__main__":
    main()
