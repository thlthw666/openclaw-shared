#!/usr/bin/env python3
import os
import re
import json
from pathlib import Path

# Config
AGENTS_ROOT = Path('/root/.openclaw/agents')
# Target agents list based on findings
TARGET_AGENTS = ['cognitive-agent', 'stock-analyst-agent', 'general-agent', 'trend-agent', 'tech-explorer-agent', 'writer-agent']
SYSTEM_DIR_NAME = 'memory-system'
LOG_NAME = 'Growth-Log.md'
RULES_NAME = 'Evolution-Rules.md'
ABSTRACT_NAME = 'Growth-Log.abstract.md'

def update_abstract(agent_path):
    system_dir = agent_path / SYSTEM_DIR_NAME
    growth_file = system_dir / LOG_NAME
    abstract_file = system_dir / ABSTRACT_NAME
    
    if not growth_file.exists():
        return False
        
    text = growth_file.read_text(encoding='utf-8')
    # Split by level 2 headers
    blocks = [b.strip() for b in re.split(r'\n(?=## )', text) if b.strip().startswith('## ')]
    recent = blocks[-5:] # Keep last 5 for abstract
    
    lines = ['# Growth Log Abstract', '', '## 最近关键成长摘要']
    if not recent:
        lines.append('- 暂无近期记录。')
    else:
        for blk in recent:
            title_line = blk.splitlines()[0]
            title = title_line.replace('##', '').strip()
            summary_parts = []
            for line in blk.splitlines()[1:]:
                s = line.strip()
                if any(s.startswith(p) for p in ['- 根因：', '- 修复：', '- 结果：']):
                    summary_parts.append(s[len('- '):])
            
            summary = '；'.join(summary_parts[:3])
            lines.append(f'- {title}{"：" + summary if summary else ""}')
            
    abstract_file.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return True

def promote_rules(agent_path):
    system_dir = agent_path / SYSTEM_DIR_NAME
    growth_file = system_dir / LOG_NAME
    rules_file = system_dir / RULES_NAME
    
    if not growth_file.exists() or not rules_file.exists():
        return 0
        
    growth_text = growth_file.read_text(encoding='utf-8')
    rules_text = rules_file.read_text(encoding='utf-8')
    
    # Simple repeat detection: count occurrences of "现象：" after normalization
    # In a real scenario, this would use semantic similarity or tags.
    # For now, we look for explicit "是否重复：是" or "repeated" markers in Growth-Log
    
    new_rules = []
    blocks = [b.strip() for b in re.split(r'\n(?=## )', growth_text) if b.strip().startswith('## ')]
    
    promoted_count = 0
    for blk in blocks:
        if '是否重复：是' in blk or '是否晋升：是' in blk:
            # Extract a rule candidate
            lines = blk.splitlines()
            title = lines[0].replace('##', '').strip()
            
            # Check if already in rules
            if title in rules_text:
                continue
                
            # Construct a rule block
            rule_content = ""
            for l in lines:
                if l.strip().startswith('- 修复：'):
                    rule_content = l.replace('- 修复：', '- 规则：').strip()
                    break
            
            if rule_content:
                new_rule = f"\n## R-AUTO-{title}\n{rule_content}\n- 来源：Growth-Log ({title})\n"
                new_rules.append(new_rule)
                promoted_count += 1
                
    if new_rules:
        with open(rules_file, 'a', encoding='utf-8') as f:
            f.write('\n'.join(new_rules))
            
    return promoted_count

def maintenance():
    report = []
    for agent_id in TARGET_AGENTS:
        agent_path = AGENTS_ROOT / agent_id / 'workspace'
        if not agent_path.exists():
            # Fallback for general-agent which might be different
            if agent_id == 'general-agent':
                agent_path = Path('/root/.openclaw/workspace-general-agent')
            else:
                continue
                
        # 1. Update Abstract
        updated = update_abstract(agent_path)
        # 2. Promote Rules
        promoted = promote_rules(agent_path)
        
        report.append(f"{agent_id}: abstract_updated={updated}, promoted_rules={promoted}")
        
    print("\n".join(report))

if __name__ == "__main__":
    maintenance()
