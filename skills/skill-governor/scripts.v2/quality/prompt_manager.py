#!/usr/bin/env python3
"""
Prompt Manager - Prompt 版本管理工具

功能：
1. Prompt 版本快照（保存 Prompt 版本）
2. Prompt 对比（对比两个版本的差异）
3. Prompt 回滚（回滚到指定版本）
4. Prompt 列表（列出所有版本）
5. Prompt 搜索（按名称/标签搜索）
6. Prompt 导出（导出为 JSON/YAML）

使用示例：
    # 保存 Prompt
    python3 prompt_manager.py save --name "task-decompose" --content "分解任务..." --tags "core,decompose"

    # 列出所有版本
    python3 prompt_manager.py list --name "task-decompose"

    # 对比两个版本
    python3 prompt_manager.py diff --name "task-decompose" --version1 v1 --version2 v2

    # 回滚到指定版本
    python3 prompt_manager.py rollback --name "task-decompose" --version v1

    # 搜索 Prompt
    python3 prompt_manager.py search --query "decompose"

    # 导出 Prompt
    python3 prompt_manager.py export --name "task-decompose" --format json --output prompt.json
"""

import argparse
import difflib
import hashlib
import json
import sys
import yaml
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PROMPTS_DIR = ROOT / 'prompts'


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


class PromptManager:
    """Prompt 版本管理器"""

    def __init__(self, prompts_dir: Path):
        self.prompts_dir = prompts_dir
        self.prompts_dir.mkdir(parents=True, exist_ok=True)

    def save(self, name: str, content: str, tags: List[str] = None, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """保存 Prompt 版本"""
        prompt_dir = self.prompts_dir / name
        prompt_dir.mkdir(parents=True, exist_ok=True)

        # 生成版本号
        versions = self._list_versions(name)
        version_num = len(versions) + 1
        version = f"v{version_num}"

        # 构建 Prompt 数据
        prompt_data = {
            'name': name,
            'version': version,
            'content': content,
            'content_hash': stable_hash(content),
            'tags': tags or [],
            'metadata': metadata or {},
            'created_at': now_iso(),
        }

        # 保存到文件
        version_file = prompt_dir / f"{version}.json"
        version_file.write_text(json.dumps(prompt_data, ensure_ascii=False, indent=2), encoding='utf-8')

        # 更新 latest 链接
        latest_file = prompt_dir / 'latest.json'
        latest_file.write_text(json.dumps(prompt_data, ensure_ascii=False, indent=2), encoding='utf-8')

        return prompt_data

    def _list_versions(self, name: str) -> List[str]:
        """列出所有版本"""
        prompt_dir = self.prompts_dir / name
        if not prompt_dir.exists():
            return []

        versions = []
        for file in prompt_dir.glob('v*.json'):
            versions.append(file.stem)

        return sorted(versions, key=lambda v: int(v[1:]))

    def list(self, name: str) -> List[Dict[str, Any]]:
        """列出 Prompt 的所有版本"""
        versions = self._list_versions(name)
        prompt_list = []

        for version in versions:
            prompt_data = self._load_version(name, version)
            if prompt_data:
                prompt_list.append({
                    'version': version,
                    'content_hash': prompt_data.get('content_hash'),
                    'tags': prompt_data.get('tags', []),
                    'created_at': prompt_data.get('created_at'),
                })

        return prompt_list

    def _load_version(self, name: str, version: str) -> Optional[Dict[str, Any]]:
        """加载指定版本"""
        version_file = self.prompts_dir / name / f"{version}.json"
        if not version_file.exists():
            return None

        return json.loads(version_file.read_text(encoding='utf-8'))

    def diff(self, name: str, version1: str, version2: str) -> str:
        """对比两个版本的差异"""
        prompt1 = self._load_version(name, version1)
        prompt2 = self._load_version(name, version2)

        if not prompt1:
            return f"Error: Version {version1} not found"
        if not prompt2:
            return f"Error: Version {version2} not found"

        content1 = prompt1['content'].splitlines(keepends=True)
        content2 = prompt2['content'].splitlines(keepends=True)

        diff = difflib.unified_diff(
            content1,
            content2,
            fromfile=f"{name}/{version1}",
            tofile=f"{name}/{version2}",
            lineterm=''
        )

        return ''.join(diff)

    def rollback(self, name: str, version: str) -> Dict[str, Any]:
        """回滚到指定版本"""
        prompt_data = self._load_version(name, version)
        if not prompt_data:
            raise ValueError(f"Version {version} not found")

        # 创建新版本（回滚版本）
        new_prompt = self.save(
            name=name,
            content=prompt_data['content'],
            tags=prompt_data.get('tags', []) + ['rollback'],
            metadata={
                'rollback_from': version,
                'original_created_at': prompt_data.get('created_at'),
            }
        )

        return new_prompt

    def search(self, query: str) -> List[Dict[str, Any]]:
        """搜索 Prompt（按名称/标签）"""
        results = []

        for prompt_dir in self.prompts_dir.iterdir():
            if not prompt_dir.is_dir():
                continue

            name = prompt_dir.name
            latest_file = prompt_dir / 'latest.json'

            if not latest_file.exists():
                continue

            prompt_data = json.loads(latest_file.read_text(encoding='utf-8'))

            # 搜索名称
            if query.lower() in name.lower():
                results.append({
                    'name': name,
                    'version': prompt_data.get('version'),
                    'tags': prompt_data.get('tags', []),
                    'created_at': prompt_data.get('created_at'),
                    'match_type': 'name',
                })
                continue

            # 搜索标签
            tags = prompt_data.get('tags', [])
            if any(query.lower() in tag.lower() for tag in tags):
                results.append({
                    'name': name,
                    'version': prompt_data.get('version'),
                    'tags': tags,
                    'created_at': prompt_data.get('created_at'),
                    'match_type': 'tag',
                })

        return results

    def export(self, name: str, output_format: str, output_path: Path, version: str = 'latest'):
        """导出 Prompt"""
        if version == 'latest':
            prompt_file = self.prompts_dir / name / 'latest.json'
        else:
            prompt_file = self.prompts_dir / name / f"{version}.json"

        if not prompt_file.exists():
            raise ValueError(f"Prompt {name}/{version} not found")

        prompt_data = json.loads(prompt_file.read_text(encoding='utf-8'))

        if output_format == 'json':
            output_path.write_text(
                json.dumps(prompt_data, ensure_ascii=False, indent=2),
                encoding='utf-8'
            )
        elif output_format == 'yaml':
            output_path.write_text(
                yaml.dump(prompt_data, allow_unicode=True, default_flow_style=False),
                encoding='utf-8'
            )
        else:
            raise ValueError(f"Unsupported format: {output_format}")

    def get(self, name: str, version: str = 'latest') -> Optional[Dict[str, Any]]:
        """获取 Prompt"""
        if version == 'latest':
            prompt_file = self.prompts_dir / name / 'latest.json'
        else:
            prompt_file = self.prompts_dir / name / f"{version}.json"

        if not prompt_file.exists():
            return None

        return json.loads(prompt_file.read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(description='Prompt Manager - Prompt 版本管理工具')
    subparsers = parser.add_subparsers(dest='command', help='命令')

    # save 命令
    save_parser = subparsers.add_parser('save', help='保存 Prompt')
    save_parser.add_argument('--name', required=True, help='Prompt 名称')
    save_parser.add_argument('--content', required=True, help='Prompt 内容')
    save_parser.add_argument('--tags', help='标签（逗号分隔）')
    save_parser.add_argument('--metadata', help='元数据（JSON）')

    # list 命令
    list_parser = subparsers.add_parser('list', help='列出所有版本')
    list_parser.add_argument('--name', required=True, help='Prompt 名称')

    # diff 命令
    diff_parser = subparsers.add_parser('diff', help='对比两个版本')
    diff_parser.add_argument('--name', required=True, help='Prompt 名称')
    diff_parser.add_argument('--version1', required=True, help='版本 1')
    diff_parser.add_argument('--version2', required=True, help='版本 2')

    # rollback 命令
    rollback_parser = subparsers.add_parser('rollback', help='回滚到指定版本')
    rollback_parser.add_argument('--name', required=True, help='Prompt 名称')
    rollback_parser.add_argument('--version', required=True, help='目标版本')

    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索 Prompt')
    search_parser.add_argument('--query', required=True, help='搜索关键词')

    # export 命令
    export_parser = subparsers.add_parser('export', help='导出 Prompt')
    export_parser.add_argument('--name', required=True, help='Prompt 名称')
    export_parser.add_argument('--format', choices=['json', 'yaml'], default='json', help='导出格式')
    export_parser.add_argument('--output', required=True, help='输出文件路径')
    export_parser.add_argument('--version', default='latest', help='版本（默认 latest）')

    # get 命令
    get_parser = subparsers.add_parser('get', help='获取 Prompt')
    get_parser.add_argument('--name', required=True, help='Prompt 名称')
    get_parser.add_argument('--version', default='latest', help='版本（默认 latest）')

    # 全局参数
    parser.add_argument('--prompts-dir', default=str(DEFAULT_PROMPTS_DIR), help='Prompts 目录')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    manager = PromptManager(Path(args.prompts_dir))

    if args.command == 'save':
        tags = args.tags.split(',') if args.tags else []
        metadata = json.loads(args.metadata) if args.metadata else {}
        result = manager.save(args.name, args.content, tags, metadata)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == 'list':
        result = manager.list(args.name)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == 'diff':
        diff = manager.diff(args.name, args.version1, args.version2)
        print(diff)

    elif args.command == 'rollback':
        result = manager.rollback(args.name, args.version)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == 'search':
        results = manager.search(args.query)
        print(json.dumps(results, ensure_ascii=False, indent=2))

    elif args.command == 'export':
        manager.export(args.name, args.format, Path(args.output), args.version)
        print(f"✅ Exported to {args.output}")

    elif args.command == 'get':
        result = manager.get(args.name, args.version)
        if result:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Error: Prompt {args.name}/{args.version} not found")
            sys.exit(1)


if __name__ == '__main__':
    main()
