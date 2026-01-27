from __future__ import annotations
import json
from typing import List
from we_agent_runtime.agent_app.agent_core.tracing import span
from we_agent_runtime.agent_app.agent_core.types import AgentResult, ChatMessage, ToolCall, LLM
from we_agent_runtime.agent_app.agent_core.tools import ToolRegistry

SYSTEM = """You are an AI agent.\nReturn JSON with keys: answer (string), tool_calls (list of {name,args}).\nIf you don't need tools, tool_calls should be an empty list.\n"""


class SimpleAgent:
    def __init__(self, llm: LLM, tools: ToolRegistry) -> None:
        self.llm: LLM = llm
        self.tools: ToolRegistry = tools

    def run(self, user_input: str) -> AgentResult:
        with span("agent.run", {"agent.input_len": len(user_input)}):
            messages: List[ChatMessage] = [
                ChatMessage(role="system", content=SYSTEM),
                ChatMessage(role="user", content=user_input),
            ]
            raw: str = self.llm.complete(messages, temperature=0.0)

            tool_calls: List[ToolCall] = []
            answer_text: str = raw
            with span("agent.parse"):
                try:
                    obj = json.loads(raw)
                    if isinstance(obj, dict) and "tool_calls" in obj:
                        answer_text = str(obj.get("answer", obj.get("response", raw)))
                        tc = obj.get("tool_calls", [])
                        if isinstance(tc, list):
                            for item in tc:
                                if isinstance(item, dict) and "name" in item:
                                    tool_calls.append(ToolCall(name=item["name"], args=item.get("args", {})))
                except Exception:
                    # treat as plain text
                    pass

            tool_outputs = []
            for tc: ToolCall in tool_calls:
                with span("agent.tool_execute", {"tool.name": tc.name}):
                    out = self.tools.call(tc.name, **(tc.args or {}))
                    tool_outputs.append({"tool": tc.name, "output": out})

            if tool_outputs:
                answer_text = answer_text + "\n\nTOOL_OUTPUTS:\n" + json.dumps(tool_outputs, ensure_ascii=False, indent=2)
            return AgentResult(answer=answer_text, tool_calls=tool_calls)
