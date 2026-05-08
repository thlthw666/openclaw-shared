#!/usr/bin/env python3
"""
Skill Evolution Orchestrator - 技能进化编排器

核心理念：
让 skill-wiki-evolver 成为"技能进化的元技能"，
用 LLM Wiki 的 7 大新功能来驱动所有技能的自动进化。

工作流：
1. 扫描所有技能
2. 对每个技能执行完整的进化流程
3. 生成进化报告

基于今日完成的 7 大功能：
- 四信号知识图谱
- 多相位检索
- 技能使用日志
- 自动深度研究
- Louvain 社区检测
- Review 机制
- 数据收集器
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

# 配置
SKILLS_DIR = Path.home() / ".openclaw" / "skills"
SCRIPTS_DIR = Path.home() / ".openclaw" / "scripts"
EVOLVE_SCRIPT = SKILLS_DIR / "skill-wiki-evolver" / "scripts" / "evolve_v2.py"

# 新功能脚本
SKILL_GRAPH_RELEVANCE = SCRIPTS_DIR / "skill_graph_relevance.py"
SKILL_SEARCH_V2 = SCRIPTS_DIR / "skill_search_v2.py"
SKILL_USAGE_LOGGER = SCRIPTS_DIR / "skill_usage_logger.py"
AUTO_RESEARCH = SCRIPTS_DIR / "auto_research.py"
SKILL_COMMUNITY_DETECTION = SCRIPTS_DIR / "skill_community_detection.py"
SKILL_REVIEW = SCRIPTS_DIR / "skill_review.py"
SKILL_DATA_COLLECTOR = SCRIPTS_DIR / "skill_data_collector.py"

class SkillEvolutionOrchestrator:
    """技能进化编排器"""
    
    def __init__(self):
        self.skills = self._load_skills()
        self.evolution_log = []
    
    def _load_skills(self) -> List[str]:
        """加载所有技能"""
        skills = []
        for skill_dir in SKILLS_DIR.iterdir():
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                skills.append(skill_dir.name)
        return skills
    
    def evolve_all(self, dry_run: bool = False):
        """对所有技能执行完整的进化流程"""
        print(f"🚀 开始技能进化编排\n")
        print(f"📊 扫描到 {len(self.skills)} 个技能\n")
        
        # Step 1: 初始化数据
        print("=" * 60)
        print("Step 1: 初始化技能数据")
        print("=" * 60)
        self._run_step("数据收集器", [
            "python3", str(SKILL_DATA_COLLECTOR), "--init"
        ], dry_run)
        
        self._run_step("更新来源文章", [
            "python3", str(SKILL_DATA_COLLECTOR), "--update-sources"
        ], dry_run)
        
        # Step 2: 计算知识图谱
        print("\n" + "=" * 60)
        print("Step 2: 计算四信号知识图谱")
        print("=" * 60)
        self._run_step("计算相关性", [
            "python3", str(SKILL_GRAPH_RELEVANCE), "--export"
        ], dry_run)
        
        # Step 3: 社区检测
        print("\n" + "=" * 60)
        print("Step 3: Louvain 社区检测")
        print("=" * 60)
        self._run_step("检测社区", [
            "python3", str(SKILL_COMMUNITY_DETECTION),
            "--export", str(Path.home() / ".openclaw" / "shared-memory" / "skill-communities.json")
        ], dry_run)
        
        # Step 4: Review 机制
        print("\n" + "=" * 60)
        print("Step 4: 生成 Review 报告")
        print("=" * 60)
        self._run_step("扫描所有技能", [
            "python3", str(SKILL_REVIEW), "--scan"
        ], dry_run)
        
        # Step 5: 对每个技能执行自动研究（只对高优先级技能）
        print("\n" + "=" * 60)
        print("Step 5: 自动深度研究（高优先级技能）")
        print("=" * 60)
        
        high_priority_skills = self._get_high_priority_skills()
        
        for skill_name in high_priority_skills[:5]:  # 只处理前 5 个
            print(f"\n🔬 研究技能: {skill_name}")
            self._run_step(f"自动研究 {skill_name}", [
                "python3", str(AUTO_RESEARCH), skill_name, "--max-gaps", "2"
            ], dry_run)
        
        # Step 6: 生成进化报告
        print("\n" + "=" * 60)
        print("Step 6: 生成进化报告")
        print("=" * 60)
        self._generate_evolution_report()
        
        print("\n🎉 技能进化编排完成！")
    
    def _run_step(self, step_name: str, command: List[str], dry_run: bool = False):
        """运行一个步骤"""
        print(f"\n▶️  {step_name}...")
        
        if dry_run:
            print(f"   [DRY RUN] 跳过执行: {' '.join(command)}")
            self.evolution_log.append({
                "step": step_name,
                "command": " ".join(command),
                "status": "skipped",
                "timestamp": datetime.now().isoformat()
            })
            return
        
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=300  # 5 分钟超时
            )
            
            if result.returncode == 0:
                print(f"   ✅ 成功")
                self.evolution_log.append({
                    "step": step_name,
                    "command": " ".join(command),
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                })
            else:
                print(f"   ❌ 失败: {result.stderr[:200]}")
                self.evolution_log.append({
                    "step": step_name,
                    "command": " ".join(command),
                    "status": "failed",
                    "error": result.stderr[:500],
                    "timestamp": datetime.now().isoformat()
                })
        
        except subprocess.TimeoutExpired:
            print(f"   ⏱️  超时")
            self.evolution_log.append({
                "step": step_name,
                "command": " ".join(command),
                "status": "timeout",
                "timestamp": datetime.now().isoformat()
            })
        
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            self.evolution_log.append({
                "step": step_name,
                "command": " ".join(command),
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
    
    def _get_high_priority_skills(self) -> List[str]:
        """获取高优先级技能（基于使用频率）"""
        # 读取使用日志
        usage_log_file = Path.home() / ".openclaw" / "logs" / "skill-usage.jsonl"
        
        if not usage_log_file.exists():
            # 如果没有使用日志，返回默认高优先级技能
            return [
                "skill-wiki-evolver",
                "skill-evolution-manager",
                "deep-research",
                "browser-automation",
                "feishu-bitable"
            ]
        
        # 统计使用频率
        skill_counts = {}
        with open(usage_log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    log = json.loads(line)
                    skill = log.get("skill", "")
                    skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        # 按使用频率排序
        sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [skill for skill, _ in sorted_skills]
    
    def _generate_evolution_report(self):
        """生成进化报告"""
        report_file = Path.home() / ".openclaw" / "shared-memory" / "skill-evolution-report.json"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_skills": len(self.skills),
            "evolution_log": self.evolution_log,
            "summary": {
                "success": sum(1 for log in self.evolution_log if log["status"] == "success"),
                "failed": sum(1 for log in self.evolution_log if log["status"] == "failed"),
                "skipped": sum(1 for log in self.evolution_log if log["status"] == "skipped"),
                "timeout": sum(1 for log in self.evolution_log if log["status"] == "timeout"),
                "error": sum(1 for log in self.evolution_log if log["status"] == "error")
            }
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 进化报告已保存: {report_file}")
        
        # 打印摘要
        print(f"\n📊 进化摘要:")
        print(f"   总技能数: {report['total_skills']}")
        print(f"   成功: {report['summary']['success']}")
        print(f"   失败: {report['summary']['failed']}")
        print(f"   跳过: {report['summary']['skipped']}")
        print(f"   超时: {report['summary']['timeout']}")
        print(f"   异常: {report['summary']['error']}")

def evolve_single_skill(skill_name: str, dry_run: bool = False):
    """对单个技能执行完整的进化流程"""
    print(f"🚀 开始进化技能: {skill_name}\n")
    
    orchestrator = SkillEvolutionOrchestrator()
    
    # Step 1: 更新数据
    print("=" * 60)
    print("Step 1: 更新技能数据")
    print("=" * 60)
    orchestrator._run_step("更新来源文章", [
        "python3", str(SKILL_DATA_COLLECTOR), "--update-sources"
    ], dry_run)
    
    # Step 2: 计算相关性
    print("\n" + "=" * 60)
    print("Step 2: 计算相关技能")
    print("=" * 60)
    orchestrator._run_step("计算相关性", [
        "python3", str(SKILL_GRAPH_RELEVANCE), "--test"
    ], dry_run)
    
    # Step 3: 自动研究
    print("\n" + "=" * 60)
    print("Step 3: 自动深度研究")
    print("=" * 60)
    orchestrator._run_step(f"自动研究 {skill_name}", [
        "python3", str(AUTO_RESEARCH), skill_name, "--max-gaps", "3"
    ], dry_run)
    
    # Step 4: Review
    print("\n" + "=" * 60)
    print("Step 4: 健康检查")
    print("=" * 60)
    orchestrator._run_step(f"Review {skill_name}", [
        "python3", str(SKILL_REVIEW), "--scan"
    ], dry_run)
    
    print(f"\n🎉 技能进化完成: {skill_name}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="技能进化编排器")
    parser.add_argument("--all", action="store_true", help="对所有技能执行进化")
    parser.add_argument("--skill", help="对单个技能执行进化")
    parser.add_argument("--dry-run", action="store_true", help="试运行（不实际执行）")
    
    args = parser.parse_args()
    
    if args.all:
        orchestrator = SkillEvolutionOrchestrator()
        orchestrator.evolve_all(dry_run=args.dry_run)
    elif args.skill:
        evolve_single_skill(args.skill, dry_run=args.dry_run)
    else:
        parser.print_help()
