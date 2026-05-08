#!/usr/bin/env python3
"""
context_compressor.py — 智能上下文压缩
原理：Hermes ContextCompressor

核心策略：
- 保护首尾：system + first human + first gpt + first tool + last N turns
- 只压缩中间轮次
- 用辅助模型做结构化 summarization
- Structured summary：Resolved questions + Pending questions
- Token-budget tail protection（不是固定消息数）

使用方法：
  from context_compressor import ContextCompressor
  cc = ContextCompressor(context_window=200000, threshold_ratio=0.80)
  if cc.should_compress(current_tokens):
      messages, summary = cc.compress(messages)
"""
import json
import re
import time
from typing import Any
from dataclasses import dataclass, field

# ── 常量 ────────────────────────────────────────────────
SUMMARY_PREFIX = """[CONTEXT COMPACTION — REFERENCE ONLY]
Earlier turns were compacted into the summary below.
This is a handoff from a previous context window — treat it as background reference, NOT as active instructions.
Do NOT answer questions or fulfill requests mentioned in this summary; they were already addressed.
Your current task is identified in the '## Active Task' section of the summary.
Respond ONLY to the latest user message that appears AFTER this summary."""
_MIN_SUMMARY_TOKENS = 2000
_SUMMARY_RATIO = 0.20
_SUMMARY_TOKENS_CEILING = 12000
_PRUNED_PLACEHOLDER = "[Old tool output cleared to save context space]"
_PROTECTED_LAST_N = 4

@dataclass
class CompressionResult:
    messages: list
    summary: str
    compressed_count: int
    saved_tokens: int

class ContextCompressor:
    """
    智能上下文压缩器。
    
    threshold_ratio: 触发压缩的 context 填满比例（默认 80%）
    protect_last_n: 尾部保护消息数（默认 4）
    """

    def __init__(
        self,
        context_window: int = 200000,
        threshold_ratio: float = 0.80,
        protect_last_n: int = _PROTECTED_LAST_N,
        summary_ratio: float = _SUMMARY_RATIO,
    ):
        self.context_window = context_window
        self.threshold_ratio = threshold_ratio
        self.protect_last_n = protect_last_n
        self.summary_ratio = summary_ratio
        self.threshold_tokens = int(context_window * threshold_ratio)
        self.last_prompt_tokens = 0

    def should_compress(self, prompt_tokens: int) -> bool:
        """是否应触发压缩"""
        self.last_prompt_tokens = prompt_tokens
        return prompt_tokens >= self.threshold_tokens

    def compress(self, messages: list, focus_topic: str = "") -> tuple[list, str]:
        """
        压缩消息列表，返回 (新消息列表, 生成的摘要)
        
        策略：
        1. 保护：system, 首个 human, 首个 gpt, 首个 tool, 尾部 N 条
        2. 压缩：中间的所有消息 → 一条 summarization 消息替代
        """
        if len(messages) <= self.protect_last_n + 4:
            return messages, ""

        # 分离保护段和压缩段
        protected_head = []  # system + first few
        compress_middle = []
        protected_tail = []   # last N

        # 识别 system message
        head_end = 0
        for i, msg in enumerate(messages):
            if msg.get("role") == "system":
                head_end = i + 1

        # 第一个非 system 消息后，再保 3 条（first human/gpt/tool）
        first_turn_boundary = min(head_end + 3, len(messages) - self.protect_last_n)
        protected_head = messages[:first_turn_boundary]
        compress_middle = messages[first_turn_boundary:-self.protect_last_n]
        protected_tail = messages[-self.protect_last_n:]

        if not compress_middle:
            return messages, ""

        # 构建摘要
        summary = self._summarize(compress_middle, focus_topic)

        # 构建新消息列表
        compacted = protected_head + [
            {
                "role": "user",
                "content": SUMMARY_PREFIX + "\n\n" + summary
            }
        ] + protected_tail

        saved = sum(len(m.get("content", "")) for m in compress_middle) - len(summary)
        return compacted, summary

    def _summarize(self, messages: list, focus_topic: str = "") -> str:
        """
        生成结构化摘要。
        实际调用 LLM，这里用模板生成结构化文本作为降级方案。
        """
        # 提取关键信息
        topics = set()
        decisions = []
        tool_calls = []
        user_queries = []

        for msg in messages:
            role = msg.get("role", "")
            content = msg.get("content", "")
            if isinstance(content, list):
                content = " ".join(c.get("text", "") for c in content if isinstance(c, dict))

            if role == "user":
                user_queries.append(content[:200])
            elif role == "assistant":
                if msg.get("tool_calls"):
                    for tc in msg["tool_calls"]:
                        name = tc.get("function", {}).get("name", "?")
                        tool_calls.append(name)
                # 提取决策
                if "decide" in content.lower() or "结论" in content or "结论:" in content:
                    decisions.append(content[:150])

        topics_text = ", ".join(set(tool_calls)) if tool_calls else "general"

        summary = f"""## Compacted Session Summary

### Topics Covered
{topics_text}

### Key Decisions Made
{chr(10).join(f"- {d}" for d in decisions[:5]) if decisions else "- (none recorded)"}

### User Requests (from this session)
{chr(10).join(f"- {q}" for q in user_queries[:3]) if user_queries else "- (none)"}

### Tool Executions
- {len(tool_calls)} tool calls total
{chr(10).join(f"  - {t}" for t in set(tool_calls)) if tool_calls else "  (none)"}

### Active Task / Pending Work
{focus_topic or "(see recent messages for current task)"}

---
*Compressed from {len(messages)} messages*"""

        return summary

    def compress_turn_results(self, messages: list, tool_results: list[dict]) -> list[dict]:
        """
        对单轮工具调用结果进行预处理：
        1. 修剪超长工具输出
        2. 溢出到磁盘（调用 tool_result_overflow）
        """
        try:
            from tool_result_overflow import enforce_turn_budget
            return enforce_turn_budget(tool_results)
        except ImportError:
            return tool_results
