#!/usr/bin/env python3
"""
Cost Optimization: 成本优化
职责: 选择合适模型，避免浪费调用
"""

import sys
import json
import argparse
from pathlib import Path

# 模型成本表（每 1M tokens）
MODEL_COSTS = {
    "ccvibe/claude-opus-4-6": {"input": 15.0, "output": 75.0},
    "codexapis/gpt-5.4": {"input": 5.0, "output": 15.0},
    "sixmq/gpt-5.4-mini": {"input": 0.15, "output": 0.6},
    "ai98/gemini-3-flash-preview": {"input": 0.075, "output": 0.3}
}

def optimize_workorder_models(workorders: list) -> dict:
    """为每个工单选择最优模型"""
    
    optimized = []
    total_cost_before = 0
    total_cost_after = 0
    
    for wo in workorders:
        tokens = wo.get("estimated_tokens", 5000)
        complexity = wo.get("complexity", "medium")  # low/medium/high
        
        # 根据复杂度选择模型
        if complexity == "low" or tokens < 5000:
            model = "sixmq/gpt-5.4-mini"
        elif complexity == "medium" or tokens < 20000:
            model = "codexapis/gpt-5.4"
        else:
            model = "ccvibe/claude-opus-4-6"
        
        # 计算成本
        cost_before = (tokens * MODEL_COSTS["ccvibe/claude-opus-4-6"]["input"] / 1_000_000) + \
                     (tokens * 0.2 * MODEL_COSTS["ccvibe/claude-opus-4-6"]["output"] / 1_000_000)
        
        cost_after = (tokens * MODEL_COSTS[model]["input"] / 1_000_000) + \
                    (tokens * 0.2 * MODEL_COSTS[model]["output"] / 1_000_000)
        
        total_cost_before += cost_before
        total_cost_after += cost_after
        
        optimized.append({
            **wo,
            "recommended_model": model,
            "estimated_cost": round(cost_after, 4)
        })
    
    savings = total_cost_before - total_cost_after
    savings_ratio = savings / total_cost_before if total_cost_before > 0 else 0
    
    return {
        "workorders": optimized,
        "total_cost_before": round(total_cost_before, 4),
        "total_cost_after": round(total_cost_after, 4),
        "savings": round(savings, 4),
        "savings_ratio": round(savings_ratio, 2)
    }

def main():
    parser = argparse.ArgumentParser(description="Cost Optimization: 成本优化")
    parser.add_argument("--input", required=True, help="输入工单 JSON 文件")
    parser.add_argument("--output", help="输出优化后的 JSON 文件")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    # 读取输入
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"错误: 文件不存在 {args.input}", file=sys.stderr)
        return 1
    
    data = json.loads(input_path.read_text())
    workorders = data.get("workorders", [])
    
    # 优化
    result = optimize_workorder_models(workorders)
    
    # 输出
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"优化完成: {args.output}")
        print(f"成本节省: ${result['savings']} ({result['savings_ratio']*100:.1f}%)")
    elif args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"优化前成本: ${result['total_cost_before']}")
        print(f"优化后成本: ${result['total_cost_after']}")
        print(f"节省: ${result['savings']} ({result['savings_ratio']*100:.1f}%)")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
