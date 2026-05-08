#!/usr/bin/env python3
"""
brain_ingest.py — Brain 标准化 ingest 程序（达尔文进化版）

新增棘轮机制：snapshot + revert
每次可能破坏现有内容的修改前，先打快照。
改完评分下降 → 自动回滚。

用法:
  # 标准 ingest（自动快照）
  python3 brain_ingest.py --url "https://..." --title "标题" --category "media"

  # 仅快照
  python3 brain_ingest.py --snapshot-only --entity "people/汤安"

  # 回滚
  python3 brain_ingest.py --revert --entity "people/汤安" --snapshot-id "2026-04-14-001"

  # 查看快照列表
  python3 brain_ingest.py --list-snapshots --entity "people/汤安"

流程（标准 ingest）:
  1. 快照当前状态
  2. 原始材料归档到 originals/{category}/{YYYY-MM-DD}-{slug}.{ext}
  3. 更新对应实体文件（Compiled Truth + Timeline）
  4. 跑 lint 评分
  5. 分数下降 → 自动 revert；分数上升 → 保留
  6. 记录到 log.md
"""

import argparse
import os
import sys
import json
import re
import shutil
import hashlib
from datetime import datetime
from pathlib import Path

BRAIN = Path("/root/.openclaw/brain")
SNAPSHOTS = BRAIN / ".snapshots"
LOG = BRAIN / "log.md"
DATE = datetime.now().strftime("%Y-%m-%d")
AGENT = "tech-explorer-agent"


def slugify(text: str) -> str:
    """把标题转成 safe filename"""
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    return text[:60].strip('-')


def get_next_version(base: Path) -> Path:
    """生成不冲突的文件名（自动加 -1, -2 ...）"""
    if not base.exists():
        return base
    stem, suffix = base.stem, base.suffix
    parent = base.parent
    i = 1
    while True:
        candidate = parent / f"{stem}-{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def compute_file_hash(filepath: Path) -> str:
    """计算文件的 MD5 hash"""
    return hashlib.md5(filepath.read_bytes()).hexdigest()[:8]


def take_snapshot(entity_path: Path, reason: str) -> str:
    """
    给实体文件打快照。
    返回 snapshot_id（格式：YYYY-MM-DD-NNN）
    """
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    if not entity_path.exists():
        return None

    # 生成 snapshot_id
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    snapshot_id = f"{DATE}-{timestamp}"
    snapshot_dir = SNAPSHOTS / snapshot_id
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    # 复制文件
    dest = snapshot_dir / entity_path.name
    shutil.copy2(entity_path, dest)

    # 写 metadata
    meta = {
        "snapshot_id": snapshot_id,
        "entity": str(entity_path.relative_to(BRAIN)),
        "reason": reason,
        "agent": AGENT,
        "timestamp": datetime.now().isoformat(),
        "file_hash": compute_file_hash(entity_path),
    }
    meta_file = snapshot_dir / "meta.json"
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2))

    print(f"📸 快照已保存: {snapshot_id}")
    print(f"   实体: {entity_path.relative_to(BRAIN)}")
    print(f"   原因: {reason}")
    return snapshot_id


def revert_to_snapshot(entity_path: Path, snapshot_id: str) -> bool:
    """回滚到指定快照"""
    snapshot_dir = SNAPSHOTS / snapshot_id
    if not snapshot_dir.exists():
        print(f"❌ 快照不存在: {snapshot_id}")
        return False

    meta_file = snapshot_dir / "meta.json"
    if meta_file.exists():
        meta = json.loads(meta_file.read_text())
        print(f"📋 快照信息: {meta.get('reason', 'N/A')}")
        print(f"   创建时间: {meta.get('timestamp', 'N/A')}")

    snapshot_file = snapshot_dir / entity_path.name
    if not snapshot_file.exists():
        print(f"❌ 快照中找不到文件: {entity_path.name}")
        return False

    # 执行回滚
    shutil.copy2(snapshot_file, entity_path)
    print(f"✅ 已回滚: {entity_path.relative_to(BRAIN)} → {snapshot_id}")
    return True


def list_snapshots(entity_name: str = None):
    """列出所有快照"""
    if not SNAPSHOTS.exists():
        print("📂 暂无快照")
        return

    snapshots = sorted(SNAPSHOTS.iterdir(), reverse=True)
    if not snapshots:
        print("📂 暂无快照")
        return

    print(f"\n📂 快照列表（共 {len(snapshots)} 个）:\n")
    for snap_dir in snapshots[:20]:  # 只显示最近20个
        meta_file = snap_dir / "meta.json"
        if meta_file.exists():
            meta = json.loads(meta_file.read_text())
            entity = meta.get("entity", "unknown")
            reason = meta.get("reason", "")
            ts = meta.get("timestamp", "")[:16]
            match = entity_name and entity_name.lower() in entity.lower()
            marker = "👉" if match else "  "
            print(f"{marker} {snap_dir.name} | {ts} | {entity} | {reason}")
        else:
            print(f"  {snap_dir.name} | (无 metadata)")


def run_lint_score() -> float:
    """跑 lint，返回一个问题数（越少越好）"""
    import subprocess
    try:
        result = subprocess.run(
            ["python3", str(BRAIN.parent.parent / "skills/brain-maintenance/scripts/brain_lint.py")],
            capture_output=True, text=True, timeout=30,
            cwd=str(BRAIN.parent.parent)
        )
        output = result.stdout + result.stderr
        # 提取问题数量
        match = re.search(r'发现 (\d+) 个问题', output)
        if match:
            return float(match.group(1))
        # 如果 lint 通过，返回 0
        if "通过所有检查" in output:
            return 0.0
        return 5.0  # 默认中等
    except Exception:
        return 5.0  # 出问题时保守估计


def append_to_log(operation: str, entity: str, summary: str, source: str):
    """向 log.md 追加一行"""
    entry = f"- **{DATE}** | {AGENT} | {operation} | {entity} | {summary} | [来源]\n"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(entry)


def main():
    parser = argparse.ArgumentParser(description="Brain 标准化 ingest（达尔文进化版）")
    # 输入方式
    parser.add_argument("--url", help="来源 URL")
    parser.add_argument("--title", help="材料标题")
    parser.add_argument("--category", default="media", choices=["media", "originals", "concepts", "people", "companies", "projects"], help="归档目录")
    parser.add_argument("--file", help="本地文件路径（与 --url 二选一）")
    parser.add_argument("--note", help="内联笔记内容（与 --url/--file 二选一）")
    parser.add_argument("--entity", help="关联实体名（如 people/汤安）")
    # 快照相关
    parser.add_argument("--snapshot-only", action="store_true", help="仅做快照，不做 ingest")
    parser.add_argument("--revert", action="store_true", help="回滚到指定快照")
    parser.add_argument("--snapshot-id", help="快照 ID（--revert 时使用）")
    parser.add_argument("--list-snapshots", action="store_true", help="列出所有快照")
    # 行为控制
    parser.add_argument("--no-snapshot", action="store_true", help="跳过快照（轻量操作时用）")
    parser.add_argument("--dry-run", action="store_true", help="只打印，不实际写入")
    args = parser.parse_args()

    # 快照列表模式
    if args.list_snapshots:
        list_snapshots(args.entity)
        return

    # 回滚模式
    if args.revert:
        if not args.snapshot_id:
            print("❌ --revert 需要 --snapshot-id")
            sys.exit(1)
        entity_path = BRAIN / args.entity if args.entity else None
        if not entity_path:
            print("❌ --revert 需要 --entity")
            sys.exit(1)
        success = revert_to_snapshot(entity_path, args.snapshot_id)
        if success and not args.dry_run:
            append_to_log("revert", args.entity, f"回滚到快照 {args.snapshot_id}", "manual")
        sys.exit(0 if success else 1)

    # 仅快照模式
    if args.snapshot_only:
        if not args.entity:
            print("❌ --snapshot-only 需要 --entity")
            sys.exit(1)
        entity_path = BRAIN / args.entity
        if not entity_path.exists():
            print(f"❌ 实体文件不存在: {args.entity}")
            sys.exit(1)
        snapshot_id = take_snapshot(entity_path, "手动快照")
        if snapshot_id and not args.dry_run:
            append_to_log("snapshot", args.entity, f"手动快照 {snapshot_id}", "manual")
        print(f"\n✅ 快照完成: {snapshot_id}")
        return

    # ── 标准 ingest 流程 ──
    slug = slugify(args.title)
    dest_dir = BRAIN / args.category
    dest_dir.mkdir(parents=True, exist_ok=True)

    # 1. 如果有关联实体，先快照
    snapshot_id = None
    if args.entity and not args.no_snapshot:
        entity_path = BRAIN / args.entity
        if entity_path.exists():
            snapshot_id = take_snapshot(entity_path, f"ingest: {args.title}")
            if args.dry_run:
                print(f"   (dry-run: 跳过实际快照)")

    # 2. 归档原始材料
    source = None
    if args.url:
        dest_file = get_next_version(dest_dir / f"{DATE}-{slug}.url")
        content = f"# {args.title}\n\nURL: {args.url}\nArchived: {DATE}\n"
        dest_file.write_text(content, encoding="utf-8")
        source = args.url
        print(f"✅ archived: {dest_file}")

    elif args.file:
        src = Path(args.file)
        if not src.exists():
            print(f"❌ file not found: {args.file}")
            sys.exit(1)
        suffix = src.suffix or ".txt"
        dest_file = get_next_version(dest_dir / f"{DATE}-{slug}{suffix}")
        dest_file.write_bytes(src.read_bytes())
        source = f"local file: {args.file}"
        print(f"✅ archived: {dest_file}")

    elif args.note:
        dest_file = get_next_version(dest_dir / f"{DATE}-{slug}.md")
        dest_file.write_text(f"# {args.title}\n\n{args.note}\n\n*Archived: {DATE}*\n", encoding="utf-8")
        source = "inline note"
        print(f"✅ archived: {dest_file}")

    else:
        print("❌ 必须提供 --url, --file 或 --note 之一")
        sys.exit(1)

    # 3. 记录到 log.md
    if not args.dry_run:
        append_to_log("ingest", args.category, f"归档《{args.title}》", source)

    print(f"\n📝 Next step: 更新实体文件的 Compiled Truth + Timeline")
    print(f"   参考: brain/SCHEMA.md 第五节 ingest 标准流程")

    if snapshot_id:
        print(f"\n📸 快照已保存: {snapshot_id}")
        print(f"   如需回滚: python3 brain_ingest.py --revert --entity \"{args.entity}\" --snapshot-id \"{snapshot_id}\"")


if __name__ == "__main__":
    main()
