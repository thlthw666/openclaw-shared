#!/usr/bin/env python3
"""
tool_result_overflow.py — 工具结果磁盘溢出
原理：Hermes 第三层防护

当工具输出超过阈值时：
1. 将完整内容写入临时文件
2. 上下文只保留 preview + 文件路径
3. 模型可通过 read 工具访问完整内容

阈值：单结果 > 100KB 或 单轮 > 200KB
"""
import os
import uuid
import hashlib
from pathlib import Path
from typing import Optional

STORAGE_DIR = Path("/tmp/openclaw-tool-results")
MAX_SINGLE_RESULT = 100 * 1024   # 100KB
MAX_TURN_TOTAL = 200 * 1024     # 200KB
PREVIEW_SIZE = 2000              # preview 保留 2KB

def ensure_storage_dir():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

def _make_id(tool_name: str, content: str) -> str:
    """生成稳定短ID"""
    h = hashlib.sha256(f"{tool_name}:{content[:200}".encode()).hexdigest()[:10]
    return f"tro_{h}"

def _truncate_at_newline(text: str, max_chars: int) -> tuple[str, bool]:
    """截断到最后一个换行符之前，返回 (preview, has_more)"""
    if len(text) <= max_chars:
        return text, False
    truncated = text[:max_chars]
    last_nl = truncated.rfind("\n")
    if last_nl > max_chars // 2:
        truncated = truncated[:last_nl + 1]
    return truncated, True

def overflow_single(content: str, tool_name: str, threshold: int = MAX_SINGLE_RESULT) -> dict:
    """
    检查单条工具结果是否需要溢出。
    返回: {"overflow": bool, "preview": str, "file_path": str, "has_more": bool, "size": int}
    """
    if len(content) <= threshold:
        return {"overflow": False, "preview": content, "file_path": "", "has_more": False, "size": len(content)}

    ensure_storage_dir()
    file_id = _make_id(tool_name, content)
    file_path = STORAGE_DIR / f"{file_id}.txt"

    file_path.write_text(content, encoding="utf-8")
    preview, has_more = _truncate_at_newline(content, PREVIEW_SIZE)

    return {
        "overflow": True,
        "preview": preview,
        "file_path": str(file_path),
        "has_more": has_more,
        "size": len(content),
        "file_id": file_id,
    }

def build_persisted_message(preview: str, has_more: bool, size: int, file_path: str, tool_name: str) -> str:
    """构建溢出后的上下文占位消息"""
    size_kb = size / 1024
    if size_kb >= 1024:
        size_str = f"{size_kb/1024:.1f} MB"
    else:
        size_str = f"{size_kb:.0f} KB"

    msg = f"""<tool-result overflow>
工具: {tool_name}
原始大小: {size_str}（{size} 字符）
预览:
{preview}
[...内容已溢出，完整内容保存于: {file_path}]
如需查看完整输出，请用 read 工具读取该文件。
</tool-result>"""
    return msg

def enforce_turn_budget(results: list[dict], threshold: int = MAX_TURN_TOTAL) -> list[dict]:
    """
    检查一轮所有工具结果的总大小，超过阈值时将最大的结果溢出到磁盘。
    results: [{"tool_name": str, "content": str, "result_key": str}, ...]
    返回处理后的 results（含溢出标记）
    """
    total = sum(len(r["content"]) for r in results)
    if total <= threshold:
        return results

    # 按大小降序，溢出最大的
    sorted_results = sorted(results, key=lambda r: len(r["content"]), reverse=True)
    largest = sorted_results[0]
    overflow = overflow_single(largest["content"], largest["tool_name"])

    if overflow["overflow"]:
        # 替换 content
        largest["content"] = build_persisted_message(
            overflow["preview"], overflow["has_more"], overflow["size"],
            overflow["file_path"], largest["tool_name"]
        )
        largest["overflowed"] = True
        largest["original_size"] = overflow["size"]

    return results

def read_overflowed(file_path: str, max_chars: Optional[int] = None) -> str:
    """读取溢出文件的内容，支持截断"""
    try:
        content = Path(file_path).read_text(encoding="utf-8")
        if max_chars and len(content) > max_chars:
            return content[:max_chars] + f"\n[...已截断，完整 {len(content)} 字符]"
        return content
    except Exception as e:
        return f"[读取失败: {e}]"

# CLI 快速测试
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        path = sys.argv[1]
        content = Path(path).read_text(encoding="utf-8") if Path(path).exists() else sys.argv[1]
    else:
        content = "x" * 300000  # 300KB 测试

    result = overflow_single(content, "test_tool")
    print(f"overflow: {result['overflow']}")
    print(f"size: {result['size']}")
    print(f"preview chars: {len(result['preview'])}")
    print(f"file_path: {result.get('file_path', '')}")
