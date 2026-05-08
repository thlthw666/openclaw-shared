#!/usr/bin/env python3
"""
Experiment Manager 单元测试
"""

import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts.v2' / 'quality'))

from experiment_manager import ExperimentManager


class TestExperimentManager(unittest.TestCase):
    """ExperimentManager 测试用例"""

    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.experiments_dir = Path(self.temp_dir)
        self.manager = ExperimentManager(self.experiments_dir)

    def test_create_experiment(self):
        """测试创建实验"""
        result = self.manager.create(
            name='test-exp',
            description='Test experiment',
            tags=['test', 'demo'],
            params={'lr': 0.001, 'batch_size': 32}
        )

        self.assertEqual(result['name'], 'test-exp')
        self.assertEqual(result['description'], 'Test experiment')
        self.assertEqual(result['tags'], ['test', 'demo'])
        self.assertEqual(result['params']['lr'], 0.001)
        self.assertEqual(result['status'], 'created')

    def test_create_duplicate_experiment(self):
        """测试创建重复实验"""
        self.manager.create('test-exp', 'Test')
        with self.assertRaises(ValueError):
            self.manager.create('test-exp', 'Test')

    def test_log_metrics(self):
        """测试记录指标"""
        self.manager.create('test-exp', 'Test')
        result = self.manager.log('test-exp', {'accuracy': 0.95, 'loss': 0.05}, step=1)

        self.assertEqual(result['status'], 'running')
        self.assertEqual(len(result['metrics']), 1)
        self.assertEqual(result['metrics'][0]['metrics']['accuracy'], 0.95)

    def test_log_multiple_metrics(self):
        """测试记录多个指标"""
        self.manager.create('test-exp', 'Test')
        self.manager.log('test-exp', {'accuracy': 0.90}, step=1)
        self.manager.log('test-exp', {'accuracy': 0.95}, step=2)
        result = self.manager.log('test-exp', {'accuracy': 0.98}, step=3)

        self.assertEqual(len(result['metrics']), 3)

    def test_log_nonexistent_experiment(self):
        """测试记录不存在的实验"""
        with self.assertRaises(ValueError):
            self.manager.log('nonexistent', {'accuracy': 0.95})

    def test_list_experiments(self):
        """测试列出实验"""
        self.manager.create('exp-1', 'Experiment 1')
        self.manager.create('exp-2', 'Experiment 2')

        results = self.manager.list()
        self.assertEqual(len(results), 2)
        names = [r['name'] for r in results]
        self.assertIn('exp-1', names)
        self.assertIn('exp-2', names)

    def test_compare_experiments(self):
        """测试对比实验"""
        self.manager.create('exp-1', 'Experiment 1')
        self.manager.log('exp-1', {'accuracy': 0.90, 'loss': 0.10})
        self.manager.log('exp-1', {'accuracy': 0.95, 'loss': 0.05})

        self.manager.create('exp-2', 'Experiment 2')
        self.manager.log('exp-2', {'accuracy': 0.92, 'loss': 0.08})

        result = self.manager.compare(['exp-1', 'exp-2'])
        self.assertIn('accuracy', result['comparison'])
        self.assertIn('loss', result['comparison'])
        self.assertEqual(result['comparison']['accuracy']['exp-1']['latest'], 0.95)
        self.assertEqual(result['comparison']['accuracy']['exp-2']['latest'], 0.92)

    def test_compare_nonexistent_experiment(self):
        """测试对比不存在的实验"""
        self.manager.create('exp-1', 'Experiment 1')
        with self.assertRaises(ValueError):
            self.manager.compare(['exp-1', 'nonexistent'])

    def test_generate_text_report(self):
        """测试生成文本报告"""
        self.manager.create('test-exp', 'Test', tags=['test'])
        self.manager.log('test-exp', {'accuracy': 0.95})

        report = self.manager.report('test-exp', 'text')
        self.assertIn('Experiment Report', report)
        self.assertIn('test-exp', report)
        self.assertIn('accuracy', report)

    def test_generate_html_report(self):
        """测试生成 HTML 报告"""
        self.manager.create('test-exp', 'Test', tags=['test'])
        self.manager.log('test-exp', {'accuracy': 0.95})

        report = self.manager.report('test-exp', 'html')
        self.assertIn('<!DOCTYPE html>', report)
        self.assertIn('test-exp', report)
        self.assertIn('accuracy', report)

    def test_search_by_name(self):
        """测试按名称搜索"""
        self.manager.create('exp-test-1', 'Test 1')
        self.manager.create('exp-test-2', 'Test 2')
        self.manager.create('other-exp', 'Other')

        results = self.manager.search('test')
        self.assertEqual(len(results), 2)

    def test_search_by_tag(self):
        """测试按标签搜索"""
        self.manager.create('exp-1', 'Exp 1', tags=['core', 'important'])
        self.manager.create('exp-2', 'Exp 2', tags=['experimental'])

        results = self.manager.search('core')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['name'], 'exp-1')

    def test_export_json(self):
        """测试导出 JSON"""
        self.manager.create('test-exp', 'Test')
        self.manager.log('test-exp', {'accuracy': 0.95})

        output_path = self.experiments_dir / 'export.json'
        self.manager.export('test-exp', 'json', output_path)
        self.assertTrue(output_path.exists())

        with output_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data['name'], 'test-exp')

    def test_export_csv(self):
        """测试导出 CSV"""
        self.manager.create('test-exp', 'Test')
        self.manager.log('test-exp', {'accuracy': 0.90, 'loss': 0.10}, step=1)
        self.manager.log('test-exp', {'accuracy': 0.95, 'loss': 0.05}, step=2)

        output_path = self.experiments_dir / 'export.csv'
        self.manager.export('test-exp', 'csv', output_path)
        self.assertTrue(output_path.exists())

        content = output_path.read_text(encoding='utf-8')
        self.assertIn('timestamp', content)
        self.assertIn('accuracy', content)
        self.assertIn('loss', content)


if __name__ == '__main__':
    unittest.main()
