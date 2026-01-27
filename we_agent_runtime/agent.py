# agent.py
from __future__ import annotations

import os
import json
from typing import Any, Dict, List, Optional

from openai import OpenAI

from tools_docs import LocalKB
from tools_terminal import TerminalTool
from tools_we import WETwitter


class AgentRuntime:
    def __init__(
        self,
        kb_dir: str = "kb",
        terminal_cwd: str = ".",
        we_local_mode: bool = False,
        we_http_base: str = "http://localhost:8080",
        model: Optional[str] = None,
    ) -> None:
        self.client = OpenAI()
        self.model: str = model or os.getenv("OPENAI_MODEL", "gpt-4o")  # set your own in env
        self.kb = LocalKB(kb_dir=kb_dir)
        self.term = TerminalTool(cwd=terminal_cwd)
        self.we = WETwitter(local_mode=we_local_mode, we_http_base=we_http_base)

    def _tools_spec(self) -> List[Dict[str, Any]]:
        # Function calling spec (JSON schema)
        return [
            {
                "type": "function",
                "function": {
                    "name": "docs_search",
                    "description": "Search local docs and return top chunks with citations.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"},
                            "topk": {"type": "integer", "minimum": 1, "maximum": 12, "default": 5},
                        },
                        "required": ["query"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "we_encode",
                    "description": "Run World Engine encode (graph reasoning) and return z/roles/feat_hat.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "payload": {"type": "object"}
                        },
                        "required": ["payload"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "terminal_run",
                    "description": "Run ONE terminal command (allowlisted). Requires approved=true.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {"type": "string"},
                            "approved": {"type": "boolean", "default": False},
                        },
                        "required": ["command"],
                    },
                },
            },
        ]

    def _dispatch_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "docs_search":
            query = str(args.get("query", ""))
            topk = int(args.get("topk", 5))
            hits: List[Dict[str, Any]] = self.kb.search(query, topk=topk)
            # Return short payload for the model (citations are stable)
            return {
                "hits": [
                    {
                        "rank": h["rank"],
                        "score": h["score"],
                        "citation": f'[{h["rank"]}] {h["doc_id"]}#chunk{h["chunk_id"]}',
                        "quote": h["quote"],
                        "doc_id": h["doc_id"],
                        "chunk_id": h["chunk_id"],
                    }
                    for h in hits
                ]
            }

        if name == "we_encode":
            payload: Any | None = args.get("payload")
            if not isinstance(payload, dict):
                return {"ok": False, "error": "payload_must_be_object"}
            out: Dict[str, Any] = self.we.encode(payload)
            return {"ok": True, "out": out}

        if name == "terminal_run":
            cmd = str(args.get("command", ""))
            approved = bool(args.get("approved", False))
            return self.term.run(cmd, approved=approved)

        return {"ok": False, "error": "unknown_tool", "tool": name}

    def run(self, user_message: str, *, system_prompt: str, max_steps: int = 10) -> Dict[str, Any]:
        """
        Agent loop:
          - send user + system to model
          - if tool calls appear, execute them
          - feed results back
          - stop when model returns final output
        """
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        tools: List[Dict[str, Any]] = self._tools_spec()

        for step in range(max_steps):
            try:
                resp = self.client.messages.create(
                    model=self.model,
                    messages=messages,
                    tools=tools,
                    max_tokens=4096,
                )
            except Exception as e:
                return {"ok": False, "error": "api_error", "message": str(e)}

            # Check for tool use
            tool_calls = []
            text_response: str = ""
            
            for item in resp.content:
                if hasattr(item, "type"):
                    if item.type == "tool_use":
                        tool_calls.append(item)
                    elif item.type == "text":
                        text_response = item.text

            if tool_calls:
                # Add assistant message with tool calls
                messages.append({"role": "assistant", "content": resp.content})
                
                # Execute each tool and collect results
                tool_results = []
                for tc in tool_calls:
                    name = tc.name
                    args = tc.input or {}
                    
                    result: Dict[str, Any] = self._dispatch_tool(name, args)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tc.id,
                        "content": json.dumps(result, ensure_ascii=False)
                    })
                
                # Add all tool results in one message
                messages.append({"role": "user", "content": tool_results})
                continue

            # Otherwise, return final text
            return {"ok": True, "reply": text_response or "No response", "steps": step + 1}

        return {"ok": False, "error": "max_steps_exceeded"}
