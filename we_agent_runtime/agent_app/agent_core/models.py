from __future__ import annotations
import hashlib
import json
from typing import List
from we_agent_runtime.agent_app.agent_core.types import ChatMessage, LLM


class EchoModel(LLM):
    """
    Deterministic, offline model used for testing and CI.
    """
    def complete(self, messages: List[ChatMessage], *, temperature: float = 0.0) -> str:
        joined: str = "\n".join(f"{m.role}:{m.content}" for m: ChatMessage in messages)
        h: str = hashlib.sha256(joined.encode("utf-8")).hexdigest()[:12]
        last_user: str = next((m.content for m: ChatMessage in reversed(messages) if m.role == "user"), "")
        return json.dumps(
            {
                "model": "echo",
                "fingerprint": h,
                "response": f"I received your request: {last_user[:200]}",
                "note": "Swap EchoModel with a real LLM backend when ready.",
            },
            ensure_ascii=False,
        )
