#!/bin/bash
# 测试 Skill Governor 新脚本

cd /root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor

echo "测试 1: Meta-Gate"
python3 scripts.new/core/meta_gate.py --task "先读取配置，然后生成方案，接着验证，最后写文档" --json

echo ""
echo "测试 2: Decompose Task"
python3 scripts.new/core/decompose_task.py --task "先读取配置，然后生成方案" --steps 4 --json

echo ""
echo "测试 3: Skill Registry"
python3 scripts.new/utils/skill_registry.py --action list

echo ""
echo "所有测试完成"
