from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol

@dataclass(frozen=True)
class ChatMessage:
    role: str  # "system" | "user" | "assistant" | "tool"
    content: str

@dataclass(frozen=True)
class ToolCall:
    name: str
    args: Dict[str, Any]

@dataclass
class AgentResult:
    answer: str
    tool_calls: List[ToolCall]
    trace_id: Optional[str] = None

class LLM(Protocol):
    def complete(self, messages: List[ChatMessage], *, temperature: float = 0.0) -> str: ...
