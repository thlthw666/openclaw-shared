#!/usr/bin/env python3
"""
Context Compression: Token 压缩
职责: 减少重复上下文加载，压缩 checkpoint
"""

import sys
import json
import argparse
from pathlib import Path

def compress_checkpoint(checkpoint_data: dict) -> dict:
    """压缩 checkpoint 数据"""
    
    # 提取关键信息
    compressed = {
        "task_id": checkpoint_data.get("task_id"),
        "workorder_id": checkpoint_data.get("workorder_id"),
        "status": checkpoint_data.get("status"),
        "key_results": {},  # 只保留关键结果
        "next_context": {}  # 下一步需要的上下文
    }
    
    # 从原始数据中提取关键结果（简化逻辑）
    if "results" in checkpoint_data:
        results = checkpoint_data["results"]
        # 只保留最终结果，丢弃中间过程
        if isinstance(results, dict):
            compressed["key_results"] = {
                k: v for k, v in results.items() 
                if not k.startswith("_") and not k.endswith("_log")
            }
    
    # 计算压缩率
    original_size = len(json.dumps(checkpoint_data))
    compressed_size = len(json.dumps(compressed))
    compression_ratio = 1 - (compressed_size / original_size) if original_size > 0 else 0
    
    compressed["_meta"] = {
        "original_size": original_size,
        "compressed_size": compressed_size,
        "compression_ratio": round(compression_ratio, 2),
        "estimated_token_saved": int((original_size - compressed_size) / 4)  # 粗略估算
    }
    
    return compressed

def main():
    parser = argparse.ArgumentParser(description="Context Compression: Token 压缩")
    parser.add_argument("--input", required=True, help="输入 checkpoint JSON 文件")
    parser.add_argument("--output", help="输出压缩后的 JSON 文件")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    # 读取输入
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"错误: 文件不存在 {args.input}", file=sys.stderr)
        return 1
    
    checkpoint_data = json.loads(input_path.read_text())
    
    # 压缩
    compressed = compress_checkpoint(checkpoint_data)
    
    # 输出
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(compressed, ensure_ascii=False, indent=2))
        print(f"压缩完成: {args.output}")
        print(f"压缩率: {compressed['_meta']['compression_ratio']*100:.1f}%")
        print(f"节省 Token: ~{compressed['_meta']['estimated_token_saved']}")
    elif args.json:
        print(json.dumps(compressed, ensure_ascii=False, indent=2))
    else:
        print(f"压缩率: {compressed['_meta']['compression_ratio']*100:.1f}%")
        print(f"原始大小: {compressed['_meta']['original_size']} bytes")
        print(f"压缩后: {compressed['_meta']['compressed_size']} bytes")
        print(f"节省 Token: ~{compressed['_meta']['estimated_token_saved']}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
