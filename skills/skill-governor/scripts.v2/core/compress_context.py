#!/usr/bin/env python3
"""
Context Compression: Token 压缩
职责: 减少重复上下文加载，压缩 checkpoint
集成: memory-optimizer 技能
"""

import sys
import json
import argparse
import subprocess
from pathlib import Path

def compress_checkpoint(checkpoint_data: dict, use_memory_optimizer: bool = True) -> dict:
    """压缩 checkpoint 数据
    
    Args:
        checkpoint_data: 原始 checkpoint 数据
        use_memory_optimizer: 是否使用 memory-optimizer 技能（默认 True）
    
    Returns:
        压缩后的数据
    """
    
    # 如果启用 memory-optimizer，尝试调用
    if use_memory_optimizer:
        try:
            result = compress_with_memory_optimizer(checkpoint_data)
            if result:
                return result
        except Exception as e:
            print(f"Warning: memory-optimizer failed, fallback to basic compression: {e}", file=sys.stderr)
    
    # 基础压缩逻辑（fallback）
    compressed = {
        "task_id": checkpoint_data.get("task_id"),
        "workorder_id": checkpoint_data.get("workorder_id"),
        "status": checkpoint_data.get("status"),
        "key_results": {},
        "next_context": {}
    }
    
    if "results" in checkpoint_data:
        results = checkpoint_data["results"]
        if isinstance(results, dict):
            compressed["key_results"] = {
                k: v for k, v in results.items() 
                if not k.startswith("_") and not k.endswith("_log")
            }
    
    original_size = len(json.dumps(checkpoint_data))
    compressed_size = len(json.dumps(compressed))
    compression_ratio = 1 - (compressed_size / original_size) if original_size > 0 else 0
    
    compressed["_meta"] = {
        "original_size": original_size,
        "compressed_size": compressed_size,
        "compression_ratio": round(compression_ratio, 2),
        "estimated_token_saved": int((original_size - compressed_size) / 4),
        "method": "basic"
    }
    
    return compressed

def compress_with_memory_optimizer(checkpoint_data: dict) -> dict:
    """使用 memory-optimizer 技能压缩
    
    调用 /root/.openclaw/skills/memory-optimizer/optimize.py
    """
    optimizer_path = Path("/root/.openclaw/skills/memory-optimizer/optimize.py")
    if not optimizer_path.exists():
        return None
    
    # 将数据转换为文本格式（memory-optimizer 接受文本输入）
    text_content = json.dumps(checkpoint_data, ensure_ascii=False, indent=2)
    
    # 调用 memory-optimizer
    result = subprocess.run(
        ["python3", str(optimizer_path), "--text", text_content, "--json"],
        capture_output=True,
        text=True,
        timeout=10
    )
    
    if result.returncode != 0:
        return None
    
    # 解析结果
    try:
        optimized = json.loads(result.stdout)
        
        # 包装为标准格式
        compressed = {
            "task_id": checkpoint_data.get("task_id"),
            "workorder_id": checkpoint_data.get("workorder_id"),
            "status": checkpoint_data.get("status"),
            "key_results": optimized.get("compressed_content", {}),
            "next_context": optimized.get("context", {}),
            "_meta": {
                "original_size": len(text_content),
                "compressed_size": len(json.dumps(optimized)),
                "compression_ratio": optimized.get("compression_ratio", 0),
                "estimated_token_saved": optimized.get("tokens_saved", 0),
                "method": "memory-optimizer"
            }
        }
        
        return compressed
    except Exception:
        return None

def main():
    parser = argparse.ArgumentParser(description="Context Compression: Token 压缩")
    parser.add_argument("--input", required=True, help="输入 checkpoint JSON 文件")
    parser.add_argument("--output", help="输出压缩后的 JSON 文件")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    parser.add_argument("--no-optimizer", action="store_true", help="禁用 memory-optimizer，使用基础压缩")
    
    args = parser.parse_args()
    
    # 读取输入
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"错误: 文件不存在 {args.input}", file=sys.stderr)
        return 1
    
    checkpoint_data = json.loads(input_path.read_text())
    
    # 压缩
    use_optimizer = not args.no_optimizer
    compressed = compress_checkpoint(checkpoint_data, use_memory_optimizer=use_optimizer)
    
    # 输出
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(compressed, ensure_ascii=False, indent=2))
        print(f"压缩完成: {args.output}")
        print(f"方法: {compressed['_meta']['method']}")
        print(f"压缩率: {compressed['_meta']['compression_ratio']*100:.1f}%")
        print(f"节省 Token: ~{compressed['_meta']['estimated_token_saved']}")
    elif args.json:
        print(json.dumps(compressed, ensure_ascii=False, indent=2))
    else:
        print(f"方法: {compressed['_meta']['method']}")
        print(f"压缩率: {compressed['_meta']['compression_ratio']*100:.1f}%")
        print(f"原始大小: {compressed['_meta']['original_size']} bytes")
        print(f"压缩后: {compressed['_meta']['compressed_size']} bytes")
        print(f"节省 Token: ~{compressed['_meta']['estimated_token_saved']}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
