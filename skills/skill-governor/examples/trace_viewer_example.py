#!/usr/bin/env python3
"""
Trace Viewer 使用示例

演示如何使用 TraceViewer 进行全链路追踪可视化。
"""

import json
import sys
from pathlib import Path

# 添加脚本路径
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts.v2' / 'runtime' / 'monitoring'))

from trace_viewer import TraceViewer


def example_basic_usage():
    """示例 1：基本使用"""
    print("=" * 80)
    print("示例 1：基本使用")
    print("=" * 80)

    # 创建 TraceViewer
    data_dir = Path(__file__).resolve().parents[1] / 'data'
    viewer = TraceViewer(data_dir)

    # 加载追踪数据
    traces = viewer.load_trace_data()
    print(f"\n✅ 加载了 {len(traces)} 条追踪记录")

    # 渲染时间线视图
    print("\n📊 时间线视图：")
    print(viewer.render_timeline(output_format='text'))


def example_identify_bottleneck():
    """示例 2：识别性能瓶颈"""
    print("\n" + "=" * 80)
    print("示例 2：识别性能瓶颈")
    print("=" * 80)

    data_dir = Path(__file__).resolve().parents[1] / 'data'
    viewer = TraceViewer(data_dir)
    viewer.load_trace_data()

    # 识别瓶颈（阈值 5 秒）
    bottlenecks = viewer.identify_bottleneck(threshold=5.0)
    print(f"\n⚠️ 发现 {len(bottlenecks)} 个性能瓶颈（阈值: 5.0s）：")

    for i, b in enumerate(bottlenecks, 1):
        print(f"\n[{i}] {b['run_id']}")
        print(f"    Duration: {b['duration']:.2f}s")
        print(f"    Phases: {b['phase_count']}")
        print(f"    Time: {b['timestamp']}")


def example_tree_view():
    """示例 3：树形视图"""
    print("\n" + "=" * 80)
    print("示例 3：树形视图")
    print("=" * 80)

    data_dir = Path(__file__).resolve().parents[1] / 'data'
    viewer = TraceViewer(data_dir)
    viewer.load_trace_data()

    # 渲染树形视图
    print("\n🌳 树形视图：")
    print(viewer.render_tree(output_format='text'))


def example_export():
    """示例 4：导出追踪"""
    print("\n" + "=" * 80)
    print("示例 4：导出追踪")
    print("=" * 80)

    data_dir = Path(__file__).resolve().parents[1] / 'data'
    viewer = TraceViewer(data_dir)
    viewer.load_trace_data()

    # 导出 JSON
    json_path = data_dir / 'trace_export.json'
    viewer.export_trace('json', json_path)
    print(f"\n✅ 导出 JSON: {json_path}")

    # 导出 HTML
    html_path = data_dir / 'trace_export.html'
    viewer.export_trace('html', html_path)
    print(f"✅ 导出 HTML: {html_path}")


def example_web_server():
    """示例 5：启动 Web 界面"""
    print("\n" + "=" * 80)
    print("示例 5：启动 Web 界面")
    print("=" * 80)

    data_dir = Path(__file__).resolve().parents[1] / 'data'
    viewer = TraceViewer(data_dir)

    print("\n🚀 启动 Web 界面...")
    print("访问 http://localhost:8081 查看追踪")
    print("按 Ctrl+C 停止服务器")

    try:
        viewer.start_web_server(port=8081)
    except KeyboardInterrupt:
        print("\n\n✅ 服务器已停止")


def example_custom_analysis():
    """示例 6：自定义分析"""
    print("\n" + "=" * 80)
    print("示例 6：自定义分析")
    print("=" * 80)

    data_dir = Path(__file__).resolve().parents[1] / 'data'
    viewer = TraceViewer(data_dir)
    traces = viewer.load_trace_data()

    # 统计成功率
    total = len(traces)
    success_count = sum(1 for t in traces if t.get('success'))
    success_rate = success_count / total if total > 0 else 0

    print(f"\n📊 统计分析：")
    print(f"    总任务数: {total}")
    print(f"    成功任务: {success_count}")
    print(f"    失败任务: {total - success_count}")
    print(f"    成功率: {success_rate * 100:.2f}%")

    # 统计平均耗时
    durations = [t.get('duration_seconds', 0) for t in traces]
    avg_duration = sum(durations) / len(durations) if durations else 0
    max_duration = max(durations) if durations else 0
    min_duration = min(durations) if durations else 0

    print(f"\n⏱️ 性能分析：")
    print(f"    平均耗时: {avg_duration:.2f}s")
    print(f"    最大耗时: {max_duration:.2f}s")
    print(f"    最小耗时: {min_duration:.2f}s")

    # 统计模板使用
    templates = {}
    for t in traces:
        tpl = t.get('selected_template', 'unknown')
        templates[tpl] = templates.get(tpl, 0) + 1

    print(f"\n📋 模板使用：")
    for tpl, count in sorted(templates.items(), key=lambda x: x[1], reverse=True):
        print(f"    {tpl}: {count} 次")


def main():
    """主函数"""
    print("🔍 Trace Viewer 使用示例")
    print("=" * 80)

    # 运行所有示例（除了 Web 服务器）
    example_basic_usage()
    example_identify_bottleneck()
    example_tree_view()
    example_export()
    example_custom_analysis()

    # 提示如何启动 Web 服务器
    print("\n" + "=" * 80)
    print("💡 提示：运行以下命令启动 Web 界面：")
    print("    python3 examples/trace_viewer_example.py --web")
    print("=" * 80)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--web', action='store_true', help='启动 Web 界面')
    args = parser.parse_args()

    if args.web:
        example_web_server()
    else:
        main()
