#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path('/root/.openclaw/workspace-general-agent')
growth = ROOT / 'memory-system' / 'Growth-Log.md'
out = ROOT / 'memory-system' / 'Growth-Log.abstract.md'

text = growth.read_text(encoding='utf-8') if growth.exists() else ''
blocks = [b.strip() for b in re.split(r'\n(?=## )', text) if b.strip().startswith('## ')]
recent = blocks[-5:]
lines = ['# Growth Log Abstract', '', '## 最近关键成长摘要']
if not recent:
    lines.append('- 暂无成长记录。')
else:
    for blk in recent:
        title = blk.splitlines()[0].replace('##', '').strip()
        bullets = []
        for line in blk.splitlines()[1:]:
            s = line.strip()
            if s.startswith('- 根因：') or s.startswith('- 修复：') or s.startswith('- 结果：') or s.startswith('- 是否晋升：'):
                bullets.append(s)
        summary = '；'.join(x[2:] if x.startswith('- ') else x for x in bullets[:3])
        lines.append(f'- {title}：{summary}' if summary else f'- {title}')
out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(out)
