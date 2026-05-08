#!/usr/bin/env python3
"""
turn_budget.py — 工具循环次数限制
原理：Hermes max_turns 防护

防止模型在工具循环里卡死：
- 计数本轮工具调用次数
- 超过 MAX_TURNS 即停止，允许模型给出最终回复
- 记录中断点，模型可继续处理

用法：
  from turn_budget import TurnBudget
  tb = TurnBudget(max_turns=10)
  # 每轮工具调用前检查
  if tb.is_exhausted():
      return tb.break_message()
"""
from dataclasses import dataclass, field
from typing import Optional

DEFAULT_MAX_TURNS = 10
WARNING_AT = 7  # 第7次时警告

@dataclass
class TurnBudget:
    max_turns: int = DEFAULT_MAX_TURNS
    warning_at: int = WARNING_AT
    _count: int = field(default=0, repr=False)
    _session_id: Optional[str] = None

    def reset(self, session_id: Optional[str] = None) -> None:
        self._count = 0
        self._session_id = session_id

    def record_turn(self) -> None:
        self._count += 1

    def get_count(self) -> int:
        return self._count

    def is_exhausted(self) -> bool:
        return self._count >= self.max_turns

    def is_warning(self) -> bool:
        return self._count >= self.warning_at and self._count < self.max_turns

    def remaining(self) -> int:
        return max(0, self.max_turns - self._count)

    def break_message(self) -> str:
        """工具循环被切断时，返回给模型的中断消息"""
        return (
            f"\n\n[工具循环上限已达 ({self.max_turns} 次)]"
            f"\n本轮工具调用被迫中断。"
            f"\n请基于已有的工具结果，给出你的最终回答或结论。"
            f"\n如需继续使用工具，请明确告知用户。"
        )

    def warning_message(self) -> str:
        """接近上限时的警告"""
        remaining = self.remaining()
        return (
            f"\n\n[工具循环警告] 还剩 {remaining} 次工具调用机会，请谨慎使用。"
        )

    def inject_if_needed(self, messages: list) -> list:
        """在 assistant 消息中注入中断/warning 消息"""
        if self.is_exhausted():
            # 在最后一条 assistant 消息后追加中断
            for i in range(len(messages) - 1, -1, -1):
                if messages[i].get("role") == "assistant":
                    content = messages[i].get("content", "")
                    if isinstance(content, list):
                        content = content[-1].get("text", "") if content else ""
                    messages[i]["content"] = content + self.break_message()
                    break
        elif self.is_warning():
            for i in range(len(messages) - 1, -1, -1):
                if messages[i].get("role") == "assistant":
                    content = messages[i].get("content", "")
                    if isinstance(content, list):
                        content = content[-1].get("text", "") if content else ""
                    messages[i]["content"] = content + self.warning_message()
                    break
        return messages


# 全局实例（按 session 管理）
_budgets: dict[str, TurnBudget] = {}

def get_budget(session_id: str, max_turns: int = DEFAULT_MAX_TURNS) -> TurnBudget:
    if session_id not in _budgets:
        _budgets[session_id] = TurnBudget(max_turns=max_turns)
    return _budgets[session_id]

def reset_budget(session_id: str) -> None:
    if session_id in _budgets:
        del _budgets[session_id]
