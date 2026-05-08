#!/usr/bin/env python3
"""
Experiment Manager - 实验管理工具

功能：
1. 实验记录（记录实验参数、结果、指标）
2. 实验对比（对比多个实验的结果）
3. 实验报告（生成实验报告）
4. 实验列表（列出所有实验）
5. 实验搜索（按名称/标签搜索）
6. 实验导出（导出为 JSON/CSV）

使用示例：
    # 创建实验
    python3 experiment_manager.py create --name "exp-001" --description "测试实验"

    # 记录指标
    python3 experiment_manager.py log --name "exp-001" --metrics '{"accuracy": 0.95, "loss": 0.05}'

    # 对比实验
    python3 experiment_manager.py compare --experiments exp-001,exp-002

    # 生成报告
    python3 experiment_manager.py report --name "exp-001" --output report.html

    # 列出所有实验
    python3 experiment_manager.py list

    # 导出实验
    python3 experiment_manager.py export --name "exp-001" --format csv --output exp.csv
"""

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_EXPERIMENTS_DIR = ROOT / 'experiments'


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()


class ExperimentManager:
    """实验管理器"""

    def __init__(self, experiments_dir: Path):
        self.experiments_dir = experiments_dir
        self.experiments_dir.mkdir(parents=True, exist_ok=True)

    def create(self, name: str, description: str = '', tags: List[str] = None, 
               params: Dict[str, Any] = None) -> Dict[str, Any]:
        """创建实验"""
        exp_dir = self.experiments_dir / name
        if exp_dir.exists():
            raise ValueError(f"Experiment {name} already exists")

        exp_dir.mkdir(parents=True, exist_ok=True)

        experiment = {
            'name': name,
            'description': description,
            'tags': tags or [],
            'params': params or {},
            'metrics': [],
            'status': 'created',
            'created_at': now_iso(),
            'updated_at': now_iso(),
        }

        self._save_experiment(name, experiment)
        return experiment

    def _save_experiment(self, name: str, experiment: Dict[str, Any]):
        """保存实验"""
        exp_file = self.experiments_dir / name / 'experiment.json'
        exp_file.write_text(json.dumps(experiment, ensure_ascii=False, indent=2), encoding='utf-8')

    def _load_experiment(self, name: str) -> Optional[Dict[str, Any]]:
        """加载实验"""
        exp_file = self.experiments_dir / name / 'experiment.json'
        if not exp_file.exists():
            return None
        return json.loads(exp_file.read_text(encoding='utf-8'))

    def log(self, name: str, metrics: Dict[str, Any], step: int = None) -> Dict[str, Any]:
        """记录指标"""
        experiment = self._load_experiment(name)
        if not experiment:
            raise ValueError(f"Experiment {name} not found")

        metric_entry = {
            'timestamp': now_iso(),
            'step': step,
            'metrics': metrics,
        }

        experiment['metrics'].append(metric_entry)
        experiment['updated_at'] = now_iso()
        experiment['status'] = 'running'

        self._save_experiment(name, experiment)
        return experiment

    def list(self) -> List[Dict[str, Any]]:
        """列出所有实验"""
        experiments = []
        for exp_dir in self.experiments_dir.iterdir():
            if not exp_dir.is_dir():
                continue

            experiment = self._load_experiment(exp_dir.name)
            if experiment:
                experiments.append({
                    'name': experiment['name'],
                    'description': experiment['description'],
                    'status': experiment['status'],
                    'tags': experiment['tags'],
                    'created_at': experiment['created_at'],
                    'metrics_count': len(experiment['metrics']),
                })

        return sorted(experiments, key=lambda x: x['created_at'], reverse=True)

    def compare(self, experiment_names: List[str]) -> Dict[str, Any]:
        """对比多个实验"""
        experiments = []
        for name in experiment_names:
            exp = self._load_experiment(name)
            if not exp:
                raise ValueError(f"Experiment {name} not found")
            experiments.append(exp)

        # 提取所有指标名称
        all_metric_keys = set()
        for exp in experiments:
            for metric_entry in exp['metrics']:
                all_metric_keys.update(metric_entry['metrics'].keys())

        # 对比结果
        comparison = {
            'experiments': experiment_names,
            'metric_keys': sorted(all_metric_keys),
            'comparison': {},
        }

        for key in all_metric_keys:
            comparison['comparison'][key] = {}
            for exp in experiments:
                values = [m['metrics'].get(key) for m in exp['metrics'] if key in m['metrics']]
                if values:
                    comparison['comparison'][key][exp['name']] = {
                        'latest': values[-1],
                        'best': max(values) if all(isinstance(v, (int, float)) for v in values) else None,
                        'worst': min(values) if all(isinstance(v, (int, float)) for v in values) else None,
                        'avg': sum(values) / len(values) if all(isinstance(v, (int, float)) for v in values) else None,
                        'count': len(values),
                    }

        return comparison

    def report(self, name: str, output_format: str = 'html') -> str:
        """生成实验报告"""
        experiment = self._load_experiment(name)
        if not experiment:
            raise ValueError(f"Experiment {name} not found")

        if output_format == 'html':
            return self._generate_html_report(experiment)
        elif output_format == 'text':
            return self._generate_text_report(experiment)
        else:
            raise ValueError(f"Unsupported format: {output_format}")

    def _generate_text_report(self, experiment: Dict[str, Any]) -> str:
        """生成文本报告"""
        lines = []
        lines.append("=" * 80)
        lines.append(f"Experiment Report: {experiment['name']}")
        lines.append("=" * 80)
        lines.append(f"\nDescription: {experiment['description']}")
        lines.append(f"Status: {experiment['status']}")
        lines.append(f"Tags: {', '.join(experiment['tags'])}")
        lines.append(f"Created: {experiment['created_at']}")
        lines.append(f"Updated: {experiment['updated_at']}")

        lines.append(f"\n{'=' * 80}")
        lines.append("Parameters:")
        lines.append("=" * 80)
        for key, value in experiment['params'].items():
            lines.append(f"  {key}: {value}")

        lines.append(f"\n{'=' * 80}")
        lines.append(f"Metrics ({len(experiment['metrics'])} entries):")
        lines.append("=" * 80)

        for i, entry in enumerate(experiment['metrics'], 1):
            lines.append(f"\n[{i}] Step {entry.get('step', 'N/A')} - {entry['timestamp']}")
            for key, value in entry['metrics'].items():
                lines.append(f"    {key}: {value}")

        lines.append("\n" + "=" * 80)
        return "\n".join(lines)

    def _generate_html_report(self, experiment: Dict[str, Any]) -> str:
        """生成 HTML 报告"""
        html_parts = []
        html_parts.append("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Experiment Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }}
        h1 {{ color: #333; border-bottom: 2px solid #4CAF50; padding-bottom: 10px; }}
        .meta {{ background: #f9f9f9; padding: 15px; border-radius: 4px; margin: 20px 0; }}
        .meta-item {{ margin: 5px 0; }}
        .section {{ margin: 30px 0; }}
        .section-title {{ font-size: 1.2em; font-weight: bold; color: #4CAF50; margin-bottom: 10px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #4CAF50; color: white; }}
        .metric-entry {{ background: #f9f9f9; padding: 10px; margin: 10px 0; border-radius: 4px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Experiment Report: {name}</h1>
        
        <div class="meta">
            <div class="meta-item"><strong>Description:</strong> {description}</div>
            <div class="meta-item"><strong>Status:</strong> {status}</div>
            <div class="meta-item"><strong>Tags:</strong> {tags}</div>
            <div class="meta-item"><strong>Created:</strong> {created_at}</div>
            <div class="meta-item"><strong>Updated:</strong> {updated_at}</div>
        </div>
        
        <div class="section">
            <div class="section-title">Parameters</div>
            <table>
                <tr><th>Parameter</th><th>Value</th></tr>
""".format(
            name=experiment['name'],
            description=experiment['description'],
            status=experiment['status'],
            tags=', '.join(experiment['tags']),
            created_at=experiment['created_at'],
            updated_at=experiment['updated_at']
        ))

        for key, value in experiment['params'].items():
            html_parts.append(f"                <tr><td>{key}</td><td>{value}</td></tr>\n")

        html_parts.append("""
            </table>
        </div>
        
        <div class="section">
            <div class="section-title">Metrics ({count} entries)</div>
""".format(count=len(experiment['metrics'])))

        for i, entry in enumerate(experiment['metrics'], 1):
            html_parts.append(f"""
            <div class="metric-entry">
                <strong>[{i}] Step {entry.get('step', 'N/A')}</strong> - {entry['timestamp']}<br>
""")
            for key, value in entry['metrics'].items():
                html_parts.append(f"                {key}: {value}<br>\n")
            html_parts.append("            </div>\n")

        html_parts.append("""
        </div>
    </div>
</body>
</html>
""")
        return "".join(html_parts)

    def search(self, query: str) -> List[Dict[str, Any]]:
        """搜索实验"""
        results = []
        for exp_dir in self.experiments_dir.iterdir():
            if not exp_dir.is_dir():
                continue

            experiment = self._load_experiment(exp_dir.name)
            if not experiment:
                continue

            # 搜索名称
            if query.lower() in experiment['name'].lower():
                results.append({
                    'name': experiment['name'],
                    'description': experiment['description'],
                    'status': experiment['status'],
                    'match_type': 'name',
                })
                continue

            # 搜索标签
            if any(query.lower() in tag.lower() for tag in experiment['tags']):
                results.append({
                    'name': experiment['name'],
                    'description': experiment['description'],
                    'status': experiment['status'],
                    'match_type': 'tag',
                })

        return results

    def export(self, name: str, output_format: str, output_path: Path):
        """导出实验"""
        experiment = self._load_experiment(name)
        if not experiment:
            raise ValueError(f"Experiment {name} not found")

        if output_format == 'json':
            output_path.write_text(
                json.dumps(experiment, ensure_ascii=False, indent=2),
                encoding='utf-8'
            )
        elif output_format == 'csv':
            self._export_csv(experiment, output_path)
        else:
            raise ValueError(f"Unsupported format: {output_format}")

    def _export_csv(self, experiment: Dict[str, Any], output_path: Path):
        """导出为 CSV"""
        if not experiment['metrics']:
            output_path.write_text('No metrics to export\n', encoding='utf-8')
            return

        # 提取所有指标键
        all_keys = set()
        for entry in experiment['metrics']:
            all_keys.update(entry['metrics'].keys())

        fieldnames = ['timestamp', 'step'] + sorted(all_keys)

        with output_path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for entry in experiment['metrics']:
                row = {
                    'timestamp': entry['timestamp'],
                    'step': entry.get('step', ''),
                }
                row.update(entry['metrics'])
                writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description='Experiment Manager - 实验管理工具')
    subparsers = parser.add_subparsers(dest='command', help='命令')

    # create 命令
    create_parser = subparsers.add_parser('create', help='创建实验')
    create_parser.add_argument('--name', required=True, help='实验名称')
    create_parser.add_argument('--description', default='', help='实验描述')
    create_parser.add_argument('--tags', help='标签（逗号分隔）')
    create_parser.add_argument('--params', help='参数（JSON）')

    # log 命令
    log_parser = subparsers.add_parser('log', help='记录指标')
    log_parser.add_argument('--name', required=True, help='实验名称')
    log_parser.add_argument('--metrics', required=True, help='指标（JSON）')
    log_parser.add_argument('--step', type=int, help='步骤')

    # list 命令
    subparsers.add_parser('list', help='列出所有实验')

    # compare 命令
    compare_parser = subparsers.add_parser('compare', help='对比实验')
    compare_parser.add_argument('--experiments', required=True, help='实验名称（逗号分隔）')

    # report 命令
    report_parser = subparsers.add_parser('report', help='生成报告')
    report_parser.add_argument('--name', required=True, help='实验名称')
    report_parser.add_argument('--format', choices=['html', 'text'], default='html', help='报告格式')
    report_parser.add_argument('--output', help='输出文件路径')

    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索实验')
    search_parser.add_argument('--query', required=True, help='搜索关键词')

    # export 命令
    export_parser = subparsers.add_parser('export', help='导出实验')
    export_parser.add_argument('--name', required=True, help='实验名称')
    export_parser.add_argument('--format', choices=['json', 'csv'], default='json', help='导出格式')
    export_parser.add_argument('--output', required=True, help='输出文件路径')

    # 全局参数
    parser.add_argument('--experiments-dir', default=str(DEFAULT_EXPERIMENTS_DIR), help='实验目录')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    manager = ExperimentManager(Path(args.experiments_dir))

    if args.command == 'create':
        tags = args.tags.split(',') if args.tags else []
        params = json.loads(args.params) if args.params else {}
        result = manager.create(args.name, args.description, tags, params)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == 'log':
        metrics = json.loads(args.metrics)
        result = manager.log(args.name, metrics, args.step)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == 'list':
        results = manager.list()
        print(json.dumps(results, ensure_ascii=False, indent=2))

    elif args.command == 'compare':
        experiment_names = args.experiments.split(',')
        result = manager.compare(experiment_names)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == 'report':
        report = manager.report(args.name, args.format)
        if args.output:
            Path(args.output).write_text(report, encoding='utf-8')
            print(f"✅ Report saved to {args.output}")
        else:
            print(report)

    elif args.command == 'search':
        results = manager.search(args.query)
        print(json.dumps(results, ensure_ascii=False, indent=2))

    elif args.command == 'export':
        manager.export(args.name, args.format, Path(args.output))
        print(f"✅ Exported to {args.output}")


if __name__ == '__main__':
    main()
