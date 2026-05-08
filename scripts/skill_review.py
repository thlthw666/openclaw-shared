#!/usr/bin/env python3
"""
技能 Review 机制

功能：
1. 标记冲突（conflicting information）
2. 标记过时内容（outdated）
3. 标记待验证内容（needs verification）
4. 定期维护提醒
5. 生成 Review 报告

基于 LLM Wiki 的核心理念：
- 主动发现知识冲突
- 标记需要人工审查的内容
- 定期维护知识库质量
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from collections import defaultdict

# 配置
SKILLS_DIR = Path.home() / ".openclaw" / "skills"
REVIEW_FILE = Path.home() / ".openclaw" / "shared-memory" / "skill-review.json"

class ReviewMarker:
    """Review 标记类型"""
    CONFLICT = "conflict"           # 冲突
    OUTDATED = "outdated"           # 过时
    NEEDS_VERIFICATION = "needs_verification"  # 待验证
    LOW_QUALITY = "low_quality"     # 低质量
    INCOMPLETE = "incomplete"       # 不完整

def load_review_data() -> Dict:
    """加载 Review 数据"""
    if not REVIEW_FILE.exists():
        return {"reviews": [], "last_updated": None}
    
    with open(REVIEW_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_review_data(data: Dict):
    """保存 Review 数据"""
    REVIEW_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    data["last_updated"] = datetime.now().isoformat()
    
    with open(REVIEW_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def mark_for_review(skill_name: str, marker: str, reason: str, details: Dict = None):
    """标记技能需要 Review"""
    data = load_review_data()
    
    review_entry = {
        "skill_name": skill_name,
        "marker": marker,
        "reason": reason,
        "details": details or {},
        "created_at": datetime.now().isoformat(),
        "status": "pending"
    }
    
    data["reviews"].append(review_entry)
    save_review_data(data)
    
    return review_entry

def detect_conflicts(skill_name: str) -> List[Dict]:
    """检测技能内部冲突"""
    conflicts = []
    
    skill_dir = SKILLS_DIR / skill_name
    
    if not skill_dir.exists():
        return conflicts
    
    # 读取 evolution.json
    evolution_file = skill_dir / "evolution.json"
    
    if not evolution_file.exists():
        return conflicts
    
    with open(evolution_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 检查 1: 来源文章冲突
    source_articles = data.get("source_articles", [])
    
    if len(source_articles) > 5:
        # 来源过多，可能存在冲突
        conflicts.append({
            "type": "too_many_sources",
            "count": len(source_articles),
            "message": f"来源文章过多（{len(source_articles)} 篇），可能存在冲突观点"
        })
    
    # 检查 2: 分析数据中的冲突标记
    analysis_data = data.get("analysis_data", {})
    
    if "conflicts" in analysis_data:
        for conflict in analysis_data["conflicts"]:
            conflicts.append({
                "type": "explicit_conflict",
                "conflict": conflict
            })
    
    return conflicts

def detect_outdated(skill_name: str, days_threshold: int = 180) -> bool:
    """检测技能是否过时"""
    skill_dir = SKILLS_DIR / skill_name
    evolution_file = skill_dir / "evolution.json"
    
    if not evolution_file.exists():
        return False
    
    with open(evolution_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 检查最后更新时间
    last_updated = data.get("last_updated")
    
    if not last_updated:
        return True  # 没有更新时间，视为过时
    
    # 移除时区信息以便比较
    last_updated_date = datetime.fromisoformat(last_updated.replace('Z', '+00:00'))
    if last_updated_date.tzinfo:
        last_updated_date = last_updated_date.replace(tzinfo=None)
    days_since_update = (datetime.now() - last_updated_date).days
    
    return days_since_update > days_threshold

def scan_all_skills() -> Dict:
    """扫描所有技能，生成 Review 报告"""
    report = {
        "conflicts": [],
        "outdated": [],
        "needs_verification": [],
        "low_quality": [],
        "incomplete": []
    }
    
    for skill_dir in SKILLS_DIR.iterdir():
        if not skill_dir.is_dir():
            continue
        
        skill_name = skill_dir.name
        
        # 检测冲突
        conflicts = detect_conflicts(skill_name)
        if conflicts:
            report["conflicts"].append({
                "skill_name": skill_name,
                "conflicts": conflicts
            })
        
        # 检测过时
        if detect_outdated(skill_name):
            report["outdated"].append(skill_name)
        
        # 检测不完整
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            report["incomplete"].append({
                "skill_name": skill_name,
                "reason": "Missing SKILL.md"
            })
        else:
            # 检查 SKILL.md 大小
            size = skill_md.stat().st_size
            if size < 500:  # 小于 500 字节
                report["incomplete"].append({
                    "skill_name": skill_name,
                    "reason": f"SKILL.md too small ({size} bytes)"
                })
    
    return report

def generate_review_report() -> str:
    """生成 Review 报告"""
    report = scan_all_skills()
    
    lines = ["# 技能 Review 报告\n"]
    lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # 冲突
    if report["conflicts"]:
        lines.append(f"\n## 🔴 冲突 ({len(report['conflicts'])} 个)\n")
        for item in report["conflicts"]:
            lines.append(f"### {item['skill_name']}\n")
            for conflict in item["conflicts"]:
                lines.append(f"- {conflict.get('message', conflict.get('type'))}\n")
    
    # 过时
    if report["outdated"]:
        lines.append(f"\n## 🟡 过时 ({len(report['outdated'])} 个)\n")
        for skill_name in report["outdated"][:20]:  # 只显示前 20 个
            lines.append(f"- {skill_name}\n")
        if len(report["outdated"]) > 20:
            lines.append(f"- ... 还有 {len(report['outdated']) - 20} 个\n")
    
    # 不完整
    if report["incomplete"]:
        lines.append(f"\n## 🟠 不完整 ({len(report['incomplete'])} 个)\n")
        for item in report["incomplete"][:20]:
            lines.append(f"- {item['skill_name']}: {item['reason']}\n")
        if len(report["incomplete"]) > 20:
            lines.append(f"- ... 还有 {len(report['incomplete']) - 20} 个\n")
    
    # 总结
    lines.append(f"\n## 📊 总结\n")
    lines.append(f"- 冲突: {len(report['conflicts'])} 个\n")
    lines.append(f"- 过时: {len(report['outdated'])} 个\n")
    lines.append(f"- 不完整: {len(report['incomplete'])} 个\n")
    
    return "".join(lines)

def get_pending_reviews() -> List[Dict]:
    """获取待处理的 Review"""
    data = load_review_data()
    
    pending = [r for r in data["reviews"] if r["status"] == "pending"]
    
    return pending

def resolve_review(skill_name: str, marker: str):
    """标记 Review 为已解决"""
    data = load_review_data()
    
    for review in data["reviews"]:
        if review["skill_name"] == skill_name and review["marker"] == marker:
            review["status"] = "resolved"
            review["resolved_at"] = datetime.now().isoformat()
    
    save_review_data(data)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="技能 Review 机制")
    parser.add_argument("--scan", action="store_true", help="扫描所有技能")
    parser.add_argument("--report", action="store_true", help="生成 Review 报告")
    parser.add_argument("--mark", help="标记技能需要 Review")
    parser.add_argument("--marker", choices=[
        ReviewMarker.CONFLICT,
        ReviewMarker.OUTDATED,
        ReviewMarker.NEEDS_VERIFICATION,
        ReviewMarker.LOW_QUALITY,
        ReviewMarker.INCOMPLETE
    ], help="Review 标记类型")
    parser.add_argument("--reason", help="标记原因")
    parser.add_argument("--pending", action="store_true", help="显示待处理的 Review")
    parser.add_argument("--resolve", help="标记 Review 为已解决")
    
    args = parser.parse_args()
    
    if args.scan or args.report:
        print("🔍 扫描所有技能...\n")
        report_text = generate_review_report()
        print(report_text)
        
        # 保存报告
        report_file = Path.home() / ".openclaw" / "shared-memory" / "skill-review-report.md"
        report_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"\n✅ 报告已保存: {report_file}")
    
    elif args.mark:
        if not args.marker or not args.reason:
            print("❌ 需要提供 --marker 和 --reason")
            exit(1)
        
        review = mark_for_review(args.mark, args.marker, args.reason)
        print(f"✅ 已标记: {args.mark} ({args.marker})")
        print(f"   原因: {args.reason}")
    
    elif args.pending:
        pending = get_pending_reviews()
        
        if not pending:
            print("✅ 没有待处理的 Review")
        else:
            print(f"📋 待处理的 Review ({len(pending)} 个):\n")
            
            for review in pending:
                print(f"- {review['skill_name']} ({review['marker']})")
                print(f"  原因: {review['reason']}")
                print(f"  创建时间: {review['created_at']}")
                print()
    
    elif args.resolve:
        if not args.marker:
            print("❌ 需要提供 --marker")
            exit(1)
        
        resolve_review(args.resolve, args.marker)
        print(f"✅ 已解决: {args.resolve} ({args.marker})")
    
    else:
        parser.print_help()
