#!/usr/bin/env python3
"""
Prompt Manager 使用示例

演示如何使用 PromptManager 进行 Prompt 版本管理。
"""

import json
import sys
from pathlib import Path

# 添加脚本路径
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts.v2' / 'quality'))

from prompt_manager import PromptManager


def example_basic_usage():
    """示例 1：基本使用"""
    print("=" * 80)
    print("示例 1：基本使用")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 保存 Prompt
    print("\n📝 保存 Prompt...")
    result = manager.save(
        name='task-decompose',
        content='请将以下任务分解为多个子任务：\n{task}',
        tags=['core', 'decompose'],
        metadata={'author': 'system', 'category': 'task-management'}
    )
    print(f"✅ 保存成功: {result['name']} {result['version']}")

    # 列出版本
    print("\n📋 列出所有版本...")
    versions = manager.list('task-decompose')
    for v in versions:
        print(f"  - {v['version']} (created: {v['created_at']})")


def example_version_management():
    """示例 2：版本管理"""
    print("\n" + "=" * 80)
    print("示例 2：版本管理")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 保存多个版本
    print("\n📝 保存多个版本...")
    manager.save('greeting', 'Hello, {name}!')
    manager.save('greeting', 'Hi {name}, how are you?')
    manager.save('greeting', 'Hey {name}! Welcome!')

    # 列出版本
    versions = manager.list('greeting')
    print(f"\n✅ 共有 {len(versions)} 个版本")

    # 获取最新版本
    latest = manager.get('greeting', 'latest')
    print(f"\n📌 最新版本: {latest['version']}")
    print(f"   内容: {latest['content']}")


def example_diff_versions():
    """示例 3：对比版本"""
    print("\n" + "=" * 80)
    print("示例 3：对比版本")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 保存两个版本
    manager.save('analysis', 'Analyze the following data:\n- Item 1\n- Item 2')
    manager.save('analysis', 'Analyze the following data:\n- Item 1\n- Item 2\n- Item 3')

    # 对比版本
    print("\n🔍 对比 v1 和 v2...")
    diff = manager.diff('analysis', 'v1', 'v2')
    print(diff)


def example_rollback():
    """示例 4：回滚版本"""
    print("\n" + "=" * 80)
    print("示例 4：回滚版本")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 保存多个版本
    manager.save('config', 'Config v1')
    manager.save('config', 'Config v2')
    manager.save('config', 'Config v3')

    print("\n📋 当前版本:")
    versions = manager.list('config')
    for v in versions:
        print(f"  - {v['version']}")

    # 回滚到 v1
    print("\n⏪ 回滚到 v1...")
    result = manager.rollback('config', 'v1')
    print(f"✅ 回滚成功: {result['version']}")
    print(f"   内容: {result['content']}")
    print(f"   标签: {result['tags']}")


def example_search():
    """示例 5：搜索 Prompt"""
    print("\n" + "=" * 80)
    print("示例 5：搜索 Prompt")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 创建多个 Prompt
    manager.save('task-decompose', 'Decompose task...', tags=['core', 'task'])
    manager.save('task-optimize', 'Optimize task...', tags=['core', 'optimization'])
    manager.save('user-greeting', 'Greet user...', tags=['ui', 'user'])

    # 按名称搜索
    print("\n🔍 搜索 'task'...")
    results = manager.search('task')
    print(f"✅ 找到 {len(results)} 个结果:")
    for r in results:
        print(f"  - {r['name']} ({r['match_type']})")

    # 按标签搜索
    print("\n🔍 搜索 'core'...")
    results = manager.search('core')
    print(f"✅ 找到 {len(results)} 个结果:")
    for r in results:
        print(f"  - {r['name']} (tags: {', '.join(r['tags'])})")


def example_export():
    """示例 6：导出 Prompt"""
    print("\n" + "=" * 80)
    print("示例 6：导出 Prompt")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 保存 Prompt
    manager.save('export-test', 'This is a test prompt', tags=['test', 'export'])

    # 导出 JSON
    json_path = prompts_dir / 'export-test.json'
    manager.export('export-test', 'json', json_path)
    print(f"\n✅ 导出 JSON: {json_path}")

    # 导出 YAML
    yaml_path = prompts_dir / 'export-test.yaml'
    manager.export('export-test', 'yaml', yaml_path)
    print(f"✅ 导出 YAML: {yaml_path}")


def example_workflow():
    """示例 7：完整工作流"""
    print("\n" + "=" * 80)
    print("示例 7：完整工作流")
    print("=" * 80)

    prompts_dir = Path(__file__).resolve().parents[1] / 'prompts'
    manager = PromptManager(prompts_dir)

    # 1. 创建初始版本
    print("\n📝 步骤 1：创建初始版本")
    manager.save(
        name='workflow-demo',
        content='Initial version',
        tags=['demo', 'v1']
    )

    # 2. 迭代改进
    print("📝 步骤 2：迭代改进")
    manager.save(
        name='workflow-demo',
        content='Improved version with more details',
        tags=['demo', 'v2']
    )

    # 3. 对比版本
    print("📝 步骤 3：对比版本")
    diff = manager.diff('workflow-demo', 'v1', 'v2')
    print(f"   差异: {len(diff.splitlines())} 行")

    # 4. 发现问题，回滚
    print("📝 步骤 4：发现问题，回滚")
    manager.rollback('workflow-demo', 'v1')

    # 5. 重新改进
    print("📝 步骤 5：重新改进")
    manager.save(
        name='workflow-demo',
        content='Better version with fixes',
        tags=['demo', 'v4']
    )

    # 6. 导出最终版本
    print("📝 步骤 6：导出最终版本")
    export_path = prompts_dir / 'workflow-demo-final.json'
    manager.export('workflow-demo', 'json', export_path)

    print(f"\n✅ 工作流完成！最终版本已导出到: {export_path}")


def main():
    """主函数"""
    print("📚 Prompt Manager 使用示例")
    print("=" * 80)

    # 运行所有示例
    example_basic_usage()
    example_version_management()
    example_diff_versions()
    example_rollback()
    example_search()
    example_export()
    example_workflow()

    print("\n" + "=" * 80)
    print("✅ 所有示例运行完成！")
    print("=" * 80)


if __name__ == '__main__':
    main()
