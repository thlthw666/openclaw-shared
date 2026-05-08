#!/usr/bin/env python3
import sys
sys.path.insert(0, '/root/.openclaw/shared-python')

from governor_harness_optimizer import run_optimization_cycle
import json

agent = None
apply = False

for i, arg in enumerate(sys.argv[1:], 1):
    if arg == "--agent" and i + 1 < len(sys.argv):
        agent = sys.argv[i + 1]
    elif arg == "--apply":
        apply = True

result = run_optimization_cycle(agent, apply=False)
print(json.dumps(result, indent=2, ensure_ascii=False))
