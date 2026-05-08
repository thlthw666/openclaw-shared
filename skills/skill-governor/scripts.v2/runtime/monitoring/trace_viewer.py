#!/usr/bin/env python3
"""
Trace Viewer - 全链路追踪可视化工具

功能：
1. 全链路追踪（显示任务执行的完整链路）
2. 性能瓶颈识别（标记耗时最长的节点）
3. 调试工具（查看每个节点的输入/输出）
4. 时间线视图（横轴时间，纵轴任务）
5. 树形视图（父子关系）
6. 导出追踪（JSON/HTML）
7. Web 界面（http://localhost:8081）

使用示例：
    # 查看追踪
    python3 trace_viewer.py --data-dir data/

    # 启动 Web 界面
    python3 trace_viewer.py --web --port 8081

    # 导出追踪
    python3 trace_viewer.py --export html --output trace.html
    python3 trace_viewer.py --export json --output trace.json

    # 识别瓶颈
    python3 trace_viewer.py --identify-bottleneck --threshold 5.0
"""

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA = ROOT / 'data'


class TraceViewer:
    """追踪查看器"""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.ledger_path = data_dir / 'execution-ledger.jsonl'
        self.shadow_path = data_dir / 'shadow-decisions.jsonl'
        self.traces: List[Dict[str, Any]] = []
        self.trace_tree: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    def load_trace_data(self) -> List[Dict[str, Any]]:
        """加载追踪数据"""
        if not self.ledger_path.exists():
            return []

        traces = []
        with self.ledger_path.open('r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    trace = json.loads(line)
                    traces.append(trace)

        self.traces = sorted(traces, key=lambda x: x.get('timestamp', ''))
        self._build_trace_tree()
        return self.traces

    def _build_trace_tree(self):
        """构建追踪树（父子关系）"""
        self.trace_tree = defaultdict(list)
        for trace in self.traces:
            parent_id = trace.get('parent_run_id') or 'root'
            self.trace_tree[parent_id].append(trace)

    def render_timeline(self, output_format: str = 'text') -> str:
        """渲染时间线视图"""
        if not self.traces:
            return "No traces found."

        if output_format == 'html':
            return self._render_timeline_html()
        else:
            return self._render_timeline_text()

    def _render_timeline_text(self) -> str:
        """渲染文本时间线"""
        lines = []
        lines.append("=" * 80)
        lines.append("Timeline View (时间线视图)")
        lines.append("=" * 80)

        for i, trace in enumerate(self.traces, 1):
            run_id = trace.get('run_id', 'unknown')
            task_id = trace.get('task_id', 'unknown')
            timestamp = trace.get('timestamp', 'unknown')
            success = trace.get('success', False)
            phase_count = trace.get('phase_count', 1)
            duration = trace.get('duration_seconds', 0)

            status = "✅" if success else "❌"
            lines.append(f"\n[{i}] {status} {run_id}")
            lines.append(f"    Task ID: {task_id}")
            lines.append(f"    Time: {timestamp}")
            lines.append(f"    Phases: {phase_count}")
            lines.append(f"    Duration: {duration:.2f}s")

            if trace.get('selected_template'):
                lines.append(f"    Template: {trace['selected_template']}")

        lines.append("\n" + "=" * 80)
        return "\n".join(lines)

    def _render_timeline_html(self) -> str:
        """渲染 HTML 时间线"""
        html_parts = []
        html_parts.append("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Trace Timeline</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        .timeline { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .trace-item { margin: 15px 0; padding: 15px; border-left: 4px solid #4CAF50; background: #f9f9f9; }
        .trace-item.failed { border-left-color: #f44336; }
        .trace-header { font-weight: bold; margin-bottom: 8px; }
        .trace-meta { color: #666; font-size: 0.9em; }
        .trace-meta span { margin-right: 15px; }
        .bottleneck { background: #fff3cd; border-left-color: #ff9800; }
    </style>
</head>
<body>
    <h1>🔍 Trace Timeline (追踪时间线)</h1>
    <div class="timeline">
""")

        for i, trace in enumerate(self.traces, 1):
            run_id = trace.get('run_id', 'unknown')
            task_id = trace.get('task_id', 'unknown')
            timestamp = trace.get('timestamp', 'unknown')
            success = trace.get('success', False)
            phase_count = trace.get('phase_count', 1)
            duration = trace.get('duration_seconds', 0)

            status = "✅" if success else "❌"
            css_class = "trace-item" if success else "trace-item failed"
            if duration > 5.0:
                css_class += " bottleneck"

            html_parts.append(f"""
        <div class="{css_class}">
            <div class="trace-header">[{i}] {status} {run_id}</div>
            <div class="trace-meta">
                <span>📋 Task: {task_id}</span>
                <span>⏰ Time: {timestamp}</span>
                <span>🔄 Phases: {phase_count}</span>
                <span>⏱️ Duration: {duration:.2f}s</span>
            </div>
        </div>
""")

        html_parts.append("""
    </div>
</body>
</html>
""")
        return "".join(html_parts)

    def render_tree(self, output_format: str = 'text') -> str:
        """渲染树形视图"""
        if not self.traces:
            return "No traces found."

        if output_format == 'html':
            return self._render_tree_html()
        else:
            return self._render_tree_text()

    def _render_tree_text(self, parent_id: str = 'root', indent: int = 0) -> str:
        """渲染文本树形视图"""
        lines = []
        if indent == 0:
            lines.append("=" * 80)
            lines.append("Tree View (树形视图)")
            lines.append("=" * 80)

        children = self.trace_tree.get(parent_id, [])
        for trace in children:
            run_id = trace.get('run_id', 'unknown')
            success = trace.get('success', False)
            duration = trace.get('duration_seconds', 0)

            status = "✅" if success else "❌"
            prefix = "  " * indent + "├─ "
            lines.append(f"{prefix}{status} {run_id} ({duration:.2f}s)")

            # 递归渲染子节点
            lines.append(self._render_tree_text(run_id, indent + 1))

        if indent == 0:
            lines.append("=" * 80)

        return "\n".join(lines)

    def _render_tree_html(self) -> str:
        """渲染 HTML 树形视图"""
        html_parts = []
        html_parts.append("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Trace Tree</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        .tree { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .tree-node { margin: 8px 0; padding: 8px; border-left: 2px solid #ddd; }
        .tree-node.level-0 { margin-left: 0; }
        .tree-node.level-1 { margin-left: 20px; }
        .tree-node.level-2 { margin-left: 40px; }
        .tree-node.level-3 { margin-left: 60px; }
    </style>
</head>
<body>
    <h1>🌳 Trace Tree (追踪树)</h1>
    <div class="tree">
""")

        def render_node(parent_id: str, level: int = 0):
            children = self.trace_tree.get(parent_id, [])
            for trace in children:
                run_id = trace.get('run_id', 'unknown')
                success = trace.get('success', False)
                duration = trace.get('duration_seconds', 0)

                status = "✅" if success else "❌"
                html_parts.append(f"""
        <div class="tree-node level-{level}">
            {status} {run_id} ({duration:.2f}s)
        </div>
""")
                render_node(run_id, level + 1)

        render_node('root', 0)

        html_parts.append("""
    </div>
</body>
</html>
""")
        return "".join(html_parts)

    def identify_bottleneck(self, threshold: float = 5.0) -> List[Dict[str, Any]]:
        """识别性能瓶颈"""
        bottlenecks = []
        for trace in self.traces:
            duration = trace.get('duration_seconds', 0)
            if duration > threshold:
                bottlenecks.append({
                    'run_id': trace.get('run_id'),
                    'task_id': trace.get('task_id'),
                    'duration': duration,
                    'timestamp': trace.get('timestamp'),
                    'phase_count': trace.get('phase_count', 1),
                })

        # 按耗时降序排序
        bottlenecks.sort(key=lambda x: x['duration'], reverse=True)
        return bottlenecks

    def export_trace(self, output_format: str, output_path: Path):
        """导出追踪"""
        if output_format == 'json':
            output_path.write_text(
                json.dumps(self.traces, ensure_ascii=False, indent=2),
                encoding='utf-8'
            )
        elif output_format == 'html':
            html = self.render_timeline(output_format='html')
            output_path.write_text(html, encoding='utf-8')
        else:
            raise ValueError(f"Unsupported format: {output_format}")

    def start_web_server(self, port: int = 8081):
        """启动 Web 界面"""
        try:
            from flask import Flask, render_template_string, jsonify
        except ImportError:
            print("Error: Flask not installed. Install with: pip install flask")
            sys.exit(1)

        app = Flask(__name__)

        @app.route('/')
        def index():
            return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Trace Viewer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .tabs { display: flex; gap: 10px; margin-bottom: 20px; }
        .tab { padding: 10px 20px; background: white; border: none; border-radius: 4px; cursor: pointer; }
        .tab.active { background: #4CAF50; color: white; }
        .content { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        iframe { width: 100%; height: 600px; border: none; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Trace Viewer (追踪查看器)</h1>
            <p>全链路追踪可视化工具</p>
        </div>
        <div class="tabs">
            <button class="tab active" onclick="showView('timeline')">Timeline (时间线)</button>
            <button class="tab" onclick="showView('tree')">Tree (树形)</button>
            <button class="tab" onclick="showView('bottleneck')">Bottleneck (瓶颈)</button>
        </div>
        <div class="content">
            <iframe id="viewer-frame" src="/api/timeline"></iframe>
        </div>
    </div>
    <script>
        function showView(view) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            event.target.classList.add('active');
            document.getElementById('viewer-frame').src = '/api/' + view;
        }
    </script>
</body>
</html>
""")

        @app.route('/api/timeline')
        def api_timeline():
            self.load_trace_data()
            return self.render_timeline(output_format='html')

        @app.route('/api/tree')
        def api_tree():
            self.load_trace_data()
            return self.render_tree(output_format='html')

        @app.route('/api/bottleneck')
        def api_bottleneck():
            self.load_trace_data()
            bottlenecks = self.identify_bottleneck()
            html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Bottleneck Analysis</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .bottleneck-list {{ background: white; padding: 20px; border-radius: 8px; }}
        .bottleneck-item {{ margin: 15px 0; padding: 15px; background: #fff3cd; border-left: 4px solid #ff9800; }}
    </style>
</head>
<body>
    <h1>⚠️ Performance Bottlenecks (性能瓶颈)</h1>
    <div class="bottleneck-list">
"""
            if not bottlenecks:
                html += "<p>No bottlenecks found (threshold: 5.0s)</p>"
            else:
                for i, b in enumerate(bottlenecks, 1):
                    html += f"""
        <div class="bottleneck-item">
            <strong>[{i}] {b['run_id']}</strong><br>
            Duration: {b['duration']:.2f}s | Phases: {b['phase_count']} | Time: {b['timestamp']}
        </div>
"""
            html += """
    </div>
</body>
</html>
"""
            return html

        @app.route('/api/data')
        def api_data():
            self.load_trace_data()
            return jsonify(self.traces)

        print(f"🚀 Starting Trace Viewer on http://localhost:{port}")
        app.run(host='0.0.0.0', port=port, debug=False)


def main():
    parser = argparse.ArgumentParser(description='Trace Viewer - 全链路追踪可视化工具')
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA), help='数据目录')
    parser.add_argument('--web', action='store_true', help='启动 Web 界面')
    parser.add_argument('--port', type=int, default=8081, help='Web 端口')
    parser.add_argument('--export', choices=['json', 'html'], help='导出格式')
    parser.add_argument('--output', help='导出文件路径')
    parser.add_argument('--view', choices=['timeline', 'tree'], default='timeline', help='视图类型')
    parser.add_argument('--identify-bottleneck', action='store_true', help='识别性能瓶颈')
    parser.add_argument('--threshold', type=float, default=5.0, help='瓶颈阈值（秒）')

    args = parser.parse_args()

    viewer = TraceViewer(Path(args.data_dir))
    viewer.load_trace_data()

    if args.web:
        viewer.start_web_server(args.port)
    elif args.export:
        if not args.output:
            print("Error: --output required when using --export")
            sys.exit(1)
        viewer.export_trace(args.export, Path(args.output))
        print(f"✅ Exported to {args.output}")
    elif args.identify_bottleneck:
        bottlenecks = viewer.identify_bottleneck(args.threshold)
        print(json.dumps(bottlenecks, ensure_ascii=False, indent=2))
    else:
        if args.view == 'timeline':
            print(viewer.render_timeline())
        elif args.view == 'tree':
            print(viewer.render_tree())


if __name__ == '__main__':
    main()
