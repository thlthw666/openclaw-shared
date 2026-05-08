#!/usr/bin/env python3
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
CANDIDATES = DATA / 'evolution-writeback-candidates.jsonl'
MERGE_SCRIPT = Path('/root/.openclaw/skills/skill-evolution-manager/scripts/merge_evolution.py')
STITCH_SCRIPT = Path('/root/.openclaw/skills/skill-evolution-manager/scripts/smart_stitch.py')
GLOBAL_SKILLS = Path('/root/.openclaw/skills')


def run_evolution_loop():
    if not CANDIDATES.exists():
        return {'ok': True, 'msg': 'no candidates found'}
    
    results = []
    with CANDIDATES.open('r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            target_skill = row.get('target_skill')
            payload = row.get('payload')
            
            skill_dir = GLOBAL_SKILLS / target_skill
            if not skill_dir.exists():
                results.append({'skill': target_skill, 'status': 'skipped', 'reason': 'skill dir not found'})
                continue
            
            # Phase 4 驱动逻辑：1. Merge
            try:
                subprocess.check_call(['python3', str(MERGE_SCRIPT), str(skill_dir), json.dumps(payload, ensure_ascii=False)])
                # 2. Stitch
                subprocess.check_call(['python3', str(STITCH_SCRIPT), str(skill_dir)])
                results.append({'skill': target_skill, 'status': 'success'})
            except Exception as exc:
                results.append({'skill': target_skill, 'status': 'failed', 'error': str(exc)})
                
    return {'ok': True, 'results': results}


if __name__ == '__main__':
    print(json.dumps(run_evolution_loop(), ensure_ascii=False, indent=2))
