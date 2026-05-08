#!/usr/bin/env python3
"""
投资书单文档维护系统 - CLI 入口
"""
import os
import sys
import argparse
from pathlib import Path

# 添加 core 目录到 Python 路径
SKILL_DIR = Path(__file__).parent
sys.path.insert(0, str(SKILL_DIR))

from core.classifier import classify_content
from core.updater import update_master, add_material
from core.validator import validate_mece
from core.linker import create_bidirectional_link
from core.git_manager import git_commit, git_history, git_rollback


# 默认知识库路径
DEFAULT_WIKI_PATH = Path.home() / ".openclaw" / "investment-book"


def init_wiki(wiki_path: Path):
    """初始化投资书知识库"""
    print(f"🚀 初始化投资书知识库：{wiki_path}")
    
    # 创建目录结构
    wiki_path.mkdir(parents=True, exist_ok=True)
    (wiki_path / "materials").mkdir(exist_ok=True)
    (wiki_path / "materials" / "images").mkdir(exist_ok=True)
    (wiki_path / "rules").mkdir(exist_ok=True)
    (wiki_path / ".state").mkdir(exist_ok=True)
    
    # 复制模板文件
    templates_dir = SKILL_DIR / "templates"
    
    # MASTER.md
    master_template = templates_dir / "MASTER.md.template"
    if master_template.exists():
        import shutil
        shutil.copy(master_template, wiki_path / "MASTER.md")
        print("✅ 创建 MASTER.md")
    
    # 规则层文件
    for rule_file in ["SCHEMA.md", "METADATA.md", "OPERATIONS.md", "FORMATS.md"]:
        rule_template = templates_dir / "rules" / rule_file
        if rule_template.exists():
            import shutil
            shutil.copy(rule_template, wiki_path / "rules" / rule_file)
            print(f"✅ 创建 rules/{rule_file}")
    
    # 初始化 Git
    os.chdir(wiki_path)
    os.system("git init")
    os.system("git add .")
    os.system('git commit -m "初始化投资书知识库"')
    print("✅ Git 仓库初始化完成")
    
    print(f"\n🎉 知识库初始化完成！路径：{wiki_path}")


def add_content(wiki_path: Path, content: str, image_path: str = None, section: str = None):
    """添加碎片信息"""
    print(f"📝 添加内容：{content[:50]}...")
    
    # 读取 SCHEMA
    schema_path = wiki_path / "rules" / "SCHEMA.md"
    if not schema_path.exists():
        print("❌ 错误：找不到 SCHEMA.md，请先运行 init")
        return
    
    # 智能分类
    if section is None:
        section = classify_content(content, schema_path)
        print(f"🎯 自动分类到：{section}")
    else:
        print(f"📍 手动指定分类：{section}")
    
    # 生成素材文件
    material_path = add_material(wiki_path, content, section, image_path)
    print(f"✅ 素材已保存：{material_path}")
    
    # 更新 MASTER.md
    update_master(wiki_path, section, content, material_path)
    print(f"✅ MASTER.md 已更新")
    
    # Git 提交
    os.chdir(wiki_path)
    git_commit(f"添加素材：{Path(material_path).stem}")
    print(f"✅ Git 提交完成")


def query_wiki(wiki_path: Path, query: str):
    """查询知识库"""
    print(f"🔍 查询：{query}")
    
    master_path = wiki_path / "MASTER.md"
    if not master_path.exists():
        print("❌ 错误：找不到 MASTER.md")
        return
    
    # 简单关键词搜索
    with open(master_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    results = []
    current_section = None
    
    for i, line in enumerate(lines):
        # 记录当前分类
        if line.startswith('#'):
            current_section = line.strip('#').strip()
        
        # 搜索关键词
        if query.lower() in line.lower():
            # 获取上下文（前后 2 行）
            context_start = max(0, i - 2)
            context_end = min(len(lines), i + 3)
            context = '\n'.join(lines[context_start:context_end])
            results.append({
                'section': current_section,
                'line': line,
                'context': context
            })
    
    if results:
        print(f"\n📍 找到 {len(results)} 处相关内容：\n")
        for idx, result in enumerate(results, 1):
            print(f"{idx}. § {result['section']}")
            print(f"   {result['line']}")
            print()
    else:
        print("❌ 未找到相关内容")


def lint_wiki(wiki_path: Path, check_mece: bool = False):
    """验证知识库"""
    print("🔍 开始验证知识库...")
    
    if check_mece:
        schema_path = wiki_path / "rules" / "SCHEMA.md"
        if not schema_path.exists():
            print("❌ 错误：找不到 SCHEMA.md")
            return
        
        result = validate_mece(schema_path)
        
        print("\n📊 MECE 验证结果：")
        print(f"✅ 互斥性：{'通过' if result['mutually_exclusive'] else '失败'}")
        print(f"✅ 完整性：{'通过' if result['collectively_exhaustive'] else '失败'}")
        
        if result['issues']:
            print("\n⚠️ 发现问题：")
            for issue in result['issues']:
                print(f"  - {issue}")
        else:
            print("\n✅ 所有检查通过")


def show_history(wiki_path: Path):
    """查看历史版本"""
    print("📜 提交历史：\n")
    os.chdir(wiki_path)
    git_history()


def rollback_version(wiki_path: Path, commit_hash: str):
    """回滚版本"""
    print(f"⏪ 回滚到版本：{commit_hash}")
    os.chdir(wiki_path)
    git_rollback(commit_hash)
    print("✅ 回滚完成")


def main():
    parser = argparse.ArgumentParser(description="投资书单文档维护系统")
    parser.add_argument("--wiki-path", type=str, default=str(DEFAULT_WIKI_PATH),
                        help="知识库路径")
    
    subparsers = parser.add_subparsers(dest="command", help="命令")
    
    # init 命令
    subparsers.add_parser("init", help="初始化知识库")
    
    # add 命令
    add_parser = subparsers.add_parser("add", help="添加碎片信息")
    add_parser.add_argument("content", nargs="?", help="内容")
    add_parser.add_argument("--image", type=str, help="图片路径")
    add_parser.add_argument("--section", type=str, help="手动指定分类")
    
    # query 命令
    query_parser = subparsers.add_parser("query", help="查询知识库")
    query_parser.add_argument("query", help="查询关键词")
    
    # lint 命令
    lint_parser = subparsers.add_parser("lint", help="验证知识库")
    lint_parser.add_argument("--check-mece", action="store_true", help="检查 MECE")
    
    # history 命令
    subparsers.add_parser("history", help="查看历史版本")
    
    # rollback 命令
    rollback_parser = subparsers.add_parser("rollback", help="回滚版本")
    rollback_parser.add_argument("commit", help="提交哈希")
    
    args = parser.parse_args()
    wiki_path = Path(args.wiki_path)
    
    if args.command == "init":
        init_wiki(wiki_path)
    elif args.command == "add":
        if not args.content and not args.image:
            print("❌ 错误：必须提供内容或图片")
            return
        add_content(wiki_path, args.content or "", args.image, args.section)
    elif args.command == "query":
        query_wiki(wiki_path, args.query)
    elif args.command == "lint":
        lint_wiki(wiki_path, args.check_mece)
    elif args.command == "history":
        show_history(wiki_path)
    elif args.command == "rollback":
        rollback_version(wiki_path, args.commit)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
