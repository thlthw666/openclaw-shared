#!/usr/bin/env python3
"""
Trace Viewer 单元测试
"""

import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts.v2' / 'runtime' / 'monitoring'))

from trace_viewer import TraceViewer


class TestTraceViewer(unittest.TestCase):
    """TraceViewer 测试用例"""

    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.data_dir = Path(self.temp_dir)
        self.ledger_path = self.data_dir / 'execution-ledger.jsonl'

        # 创建测试数据
        test_traces = [
            {
                'run_id': 'run-001',
                'task_id': 'task-001',
                'timestamp': '2026-04-21T10:00:00+08:00',
                'success': True,
                'phase_count': 3,
                'duration_seconds': 2.5,
                'selected_template': 'template-a',
            },
            {
                'run_id': 'run-002',
                'task_id': 'task-002',
                'timestamp': '2026-04-21T10:05:00+08:00',
                'success': False,
                'phase_count': 1,
                'duration_seconds': 0.8,
                'selected_template': 'template-b',
            },
            {
                'run_id': 'run-003',
                'task_id': 'task-003',
                'timestamp': '2026-04-21T10:10:00+08:00',
                'success': True,
                'phase_count': 5,
                'duration_seconds': 8.2,
                'selected_template': 'template-c',
                'parent_run_id': 'run-001',
            },
        ]

        with self.ledger_path.open('w', encoding='utf-8') as f:
            for trace in test_traces:
                f.write(json.dumps(trace, ensure_ascii=False) + '\n')

        self.viewer = TraceViewer(self.data_dir)

    def test_load_trace_data(self):
        """测试加载追踪数据"""
        traces = self.viewer.load_trace_data()
        self.assertEqual(len(traces), 3)
        self.assertEqual(traces[0]['run_id'], 'run-001')
        self.assertEqual(traces[1]['run_id'], 'run-002')
        self.assertEqual(traces[2]['run_id'], 'run-003')

    def test_render_timeline_text(self):
        """测试渲染文本时间线"""
        self.viewer.load_trace_data()
        timeline = self.viewer.render_timeline(output_format='text')
        self.assertIn('Timeline View', timeline)
        self.assertIn('run-001', timeline)
        self.assertIn('run-002', timeline)
        self.assertIn('run-003', timeline)
        self.assertIn('✅', timeline)
        self.assertIn('❌', timeline)

    def test_render_timeline_html(self):
        """测试渲染 HTML 时间线"""
        self.viewer.load_trace_data()
        html = self.viewer.render_timeline(output_format='html')
        self.assertIn('<!DOCTYPE html>', html)
        self.assertIn('Trace Timeline', html)
        self.assertIn('run-001', html)
        self.assertIn('run-002', html)
        self.assertIn('run-003', html)

    def test_render_tree_text(self):
        """测试渲染文本树形视图"""
        self.viewer.load_trace_data()
        tree = self.viewer.render_tree(output_format='text')
        self.assertIn('Tree View', tree)
        self.assertIn('run-001', tree)
        self.assertIn('run-003', tree)

    def test_render_tree_html(self):
        """测试渲染 HTML 树形视图"""
        self.viewer.load_trace_data()
        html = self.viewer.render_tree(output_format='html')
        self.assertIn('<!DOCTYPE html>', html)
        self.assertIn('Trace Tree', html)
        self.assertIn('run-001', html)

    def test_identify_bottleneck(self):
        """测试识别性能瓶颈"""
        self.viewer.load_trace_data()
        bottlenecks = self.viewer.identify_bottleneck(threshold=5.0)
        self.assertEqual(len(bottlenecks), 1)
        self.assertEqual(bottlenecks[0]['run_id'], 'run-003')
        self.assertEqual(bottlenecks[0]['duration'], 8.2)

    def test_identify_bottleneck_no_results(self):
        """测试识别性能瓶颈（无结果）"""
        self.viewer.load_trace_data()
        bottlenecks = self.viewer.identify_bottleneck(threshold=10.0)
        self.assertEqual(len(bottlenecks), 0)

    def test_export_json(self):
        """测试导出 JSON"""
        self.viewer.load_trace_data()
        output_path = self.data_dir / 'trace.json'
        self.viewer.export_trace('json', output_path)
        self.assertTrue(output_path.exists())

        with output_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(len(data), 3)

    def test_export_html(self):
        """测试导出 HTML"""
        self.viewer.load_trace_data()
        output_path = self.data_dir / 'trace.html'
        self.viewer.export_trace('html', output_path)
        self.assertTrue(output_path.exists())

        html = output_path.read_text(encoding='utf-8')
        self.assertIn('<!DOCTYPE html>', html)
        self.assertIn('Trace Timeline', html)

    def test_build_trace_tree(self):
        """测试构建追踪树"""
        self.viewer.load_trace_data()
        self.assertIn('root', self.viewer.trace_tree)
        self.assertIn('run-001', self.viewer.trace_tree)
        self.assertEqual(len(self.viewer.trace_tree['root']), 2)
        self.assertEqual(len(self.viewer.trace_tree['run-001']), 1)

    def test_empty_traces(self):
        """测试空追踪"""
        empty_dir = Path(tempfile.mkdtemp())
        viewer = TraceViewer(empty_dir)
        traces = viewer.load_trace_data()
        self.assertEqual(len(traces), 0)
        self.assertEqual(viewer.render_timeline(), "No traces found.")
        self.assertEqual(viewer.render_tree(), "No traces found.")


if __name__ == '__main__':
    unittest.main()
