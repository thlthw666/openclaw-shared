#!/usr/bin/env python3
import json
from pathlib import Path

OLD = Path('/root/.openclaw/skills/dinoxai-notes/config/settings.json')
NEW = Path.home() / '.config' / 'dinox' / 'config.json'
NEW.parent.mkdir(parents=True, exist_ok=True)

if not OLD.exists():
    raise SystemExit(f'old settings not found: {OLD}')

old = json.loads(OLD.read_text(encoding='utf-8'))
token = (old.get('api_token') or '').strip()
if not token:
    raise SystemExit('old settings.json does not contain api_token')

if NEW.exists():
    data = json.loads(NEW.read_text(encoding='utf-8'))
else:
    data = {}

auth = data.get('auth') or {}
auth['authorization'] = token
data['auth'] = auth
NEW.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(str(NEW))
