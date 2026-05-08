#!/usr/bin/env python3
"""
Prompt Manager 单元测试
"""

import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts.v2' / 'quality'))

from prompt_manager import PromptManager


class TestPromptManager(unittest.TestCase):
    """PromptManager 测试用例"""

    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.prompts_dir = Path(self.temp_dir)
        self.manager = PromptManager(self.prompts_dir)

    def test_save_prompt(self):
        """测试保存 Prompt"""
        result = self.manager.save(
            name='test-prompt',
            content='This is a test prompt',
            tags=['test', 'demo'],
            metadata={'author': 'test-user'}
        )

        self.assertEqual(result['name'], 'test-prompt')
        self.assertEqual(result['version'], 'v1')
        self.assertEqual(result['content'], 'This is a test prompt')
        self.assertEqual(result['tags'], ['test', 'demo'])
        self.assertEqual(result['metadata']['author'], 'test-user')

    def test_save_multiple_versions(self):
        """测试保存多个版本"""
        self.manager.save('test-prompt', 'Version 1')
        self.manager.save('test-prompt', 'Version 2')
        self.manager.save('test-prompt', 'Version 3')

        versions = self.manager.list('test-prompt')
        self.assertEqual(len(versions), 3)
        self.assertEqual(versions[0]['version'], 'v1')
        self.assertEqual(versions[1]['version'], 'v2')
        self.assertEqual(versions[2]['version'], 'v3')

    def test_list_versions(self):
        """测试列出版本"""
        self.manager.save('test-prompt', 'Version 1', tags=['v1'])
        self.manager.save('test-prompt', 'Version 2', tags=['v2'])

        versions = self.manager.list('test-prompt')
        self.assertEqual(len(versions), 2)
        self.assertIn('v1', versions[0]['tags'])
        self.assertIn('v2', versions[1]['tags'])

    def test_list_nonexistent_prompt(self):
        """测试列出不存在的 Prompt"""
        versions = self.manager.list('nonexistent')
        self.assertEqual(len(versions), 0)

    def test_diff_versions(self):
        """测试对比版本"""
        self.manager.save('test-prompt', 'Line 1\nLine 2\nLine 3')
        self.manager.save('test-prompt', 'Line 1\nLine 2 modified\nLine 3')

        diff = self.manager.diff('test-prompt', 'v1', 'v2')
        self.assertIn('Line 2', diff)
        self.assertIn('modified', diff)

    def test_diff_nonexistent_version(self):
        """测试对比不存在的版本"""
        self.manager.save('test-prompt', 'Content')
        diff = self.manager.diff('test-prompt', 'v1', 'v999')
        self.assertIn('not found', diff)

    def test_rollback(self):
        """测试回滚"""
        self.manager.save('test-prompt', 'Version 1')
        self.manager.save('test-prompt', 'Version 2')
        self.manager.save('test-prompt', 'Version 3')

        result = self.manager.rollback('test-prompt', 'v1')
        self.assertEqual(result['version'], 'v4')
        self.assertEqual(result['content'], 'Version 1')
        self.assertIn('rollback', result['tags'])
        self.assertEqual(result['metadata']['rollback_from'], 'v1')

    def test_rollback_nonexistent_version(self):
        """测试回滚不存在的版本"""
        self.manager.save('test-prompt', 'Content')
        with self.assertRaises(ValueError):
            self.manager.rollback('test-prompt', 'v999')

    def test_search_by_name(self):
        """测试按名称搜索"""
        self.manager.save('task-decompose', 'Content 1')
        self.manager.save('task-optimize', 'Content 2')
        self.manager.save('other-prompt', 'Content 3')

        results = self.manager.search('task')
        self.assertEqual(len(results), 2)
        names = [r['name'] for r in results]
        self.assertIn('task-decompose', names)
        self.assertIn('task-optimize', names)

    def test_search_by_tag(self):
        """测试按标签搜索"""
        self.manager.save('prompt-1', 'Content 1', tags=['core', 'important'])
        self.manager.save('prompt-2', 'Content 2', tags=['experimental'])
        self.manager.save('prompt-3', 'Content 3', tags=['core'])

        results = self.manager.search('core')
        self.assertEqual(len(results), 2)

    def test_search_no_results(self):
        """测试搜索无结果"""
        self.manager.save('test-prompt', 'Content')
        results = self.manager.search('nonexistent')
        self.assertEqual(len(results), 0)

    def test_export_json(self):
        """测试导出 JSON"""
        self.manager.save('test-prompt', 'Test content', tags=['test'])
        output_path = self.prompts_dir / 'export.json'

        self.manager.export('test-prompt', 'json', output_path)
        self.assertTrue(output_path.exists())

        with output_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data['name'], 'test-prompt')
        self.assertEqual(data['content'], 'Test content')

    def test_export_yaml(self):
        """测试导出 YAML"""
        self.manager.save('test-prompt', 'Test content', tags=['test'])
        output_path = self.prompts_dir / 'export.yaml'

        self.manager.export('test-prompt', 'yaml', output_path)
        self.assertTrue(output_path.exists())

        content = output_path.read_text(encoding='utf-8')
        self.assertIn('name: test-prompt', content)
        self.assertIn('content: Test content', content)

    def test_export_specific_version(self):
        """测试导出指定版本"""
        self.manager.save('test-prompt', 'Version 1')
        self.manager.save('test-prompt', 'Version 2')

        output_path = self.prompts_dir / 'export.json'
        self.manager.export('test-prompt', 'json', output_path, version='v1')

        with output_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data['content'], 'Version 1')

    def test_export_nonexistent_prompt(self):
        """测试导出不存在的 Prompt"""
        output_path = self.prompts_dir / 'export.json'
        with self.assertRaises(ValueError):
            self.manager.export('nonexistent', 'json', output_path)

    def test_get_latest(self):
        """测试获取最新版本"""
        self.manager.save('test-prompt', 'Version 1')
        self.manager.save('test-prompt', 'Version 2')

        result = self.manager.get('test-prompt', 'latest')
        self.assertEqual(result['version'], 'v2')
        self.assertEqual(result['content'], 'Version 2')

    def test_get_specific_version(self):
        """测试获取指定版本"""
        self.manager.save('test-prompt', 'Version 1')
        self.manager.save('test-prompt', 'Version 2')

        result = self.manager.get('test-prompt', 'v1')
        self.assertEqual(result['version'], 'v1')
        self.assertEqual(result['content'], 'Version 1')

    def test_get_nonexistent_prompt(self):
        """测试获取不存在的 Prompt"""
        result = self.manager.get('nonexistent', 'latest')
        self.assertIsNone(result)

    def test_content_hash(self):
        """测试内容哈希"""
        result = self.manager.save('test-prompt', 'Test content')
        self.assertIsNotNone(result['content_hash'])
        self.assertEqual(len(result['content_hash']), 16)

    def test_created_at(self):
        """测试创建时间"""
        result = self.manager.save('test-prompt', 'Test content')
        self.assertIsNotNone(result['created_at'])
        self.assertIn('T', result['created_at'])


if __name__ == '__main__':
    unittest.main()
