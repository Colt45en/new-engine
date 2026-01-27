# agent.py
from __future__ import annotations

import json
from typing import Any, Dict, List, cast

import requests

from tools_docs import LocalKB
from tools_terminal import TerminalTool
from tools_we import WETwitter


class OllamaAgent:
    def __init__(
        self,
        model: str = "qwen3",
        ollama_base: str = "http://localhost:11434",
        kb_dir: str = "kb",
        term_cwd: str = ".",
        we_http_base: str = "http://localhost:8081",
    ) -> None:
        self.model: str = model
        self.ollama_base: str = ollama_base.rstrip("/")
        self.kb = LocalKB(kb_dir=kb_dir)
        self.term = TerminalTool(cwd=term_cwd)
        self.we = WETwitter(we_http_base=we_http_base)

    def _tools_schema(self) -> List[Dict[str, Any]]:
        # Ollama tool schema matches the "type:function" JSON schema format.
        return [
            {
                "type": "function",
                "function": {
                    "name": "docs_search",
                    "description": "Search local docs in ./kb and return top chunks with citations.",
                    "parameters": {
                        "type": "object",
                        "required": ["query"],
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "topk": {"type": "integer", "minimum": 1, "maximum": 12, "default": 5},
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "we_encode",
                    "description": "Run World Engine encode (graph reasoning). Payload structure is WE-defined.",
                    "parameters": {
                        "type": "object",
                        "required": ["payload"],
                        "properties": {"payload": {"type": "object"}},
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
                        "required": ["command"],
                        "properties": {
                            "command": {"type": "string"},
                            "approved": {"type": "boolean", "default": False},
                        },
                    },
                },
            },
        ]

    def _dispatch(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name == "docs_search":
            query = str(args.get("query", ""))
            topk = int(args.get("topk", 5))
            hits: List[Dict[str, Any]] = self.kb.search(query, topk=topk)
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

        if tool_name == "we_encode":
            payload_raw: Any | None = args.get("payload")
            if not isinstance(payload_raw, dict):
                return {"ok": False, "error": "payload_must_be_object"}
            # Normalize and ensure string keys for the payload to satisfy the encode signature
            payload_raw_dict: Dict[Any, Any] = cast(Dict[Any, Any], payload_raw)
            payload: Dict[str, Any] = {str(k): v for k, v in payload_raw_dict.items()}
            try:
                out: Dict[str, Any] = self.we.encode(payload)
                return {"ok": True, "out": out}
            except Exception as e:
                return {"ok": False, "error": str(e)}

        if tool_name == "terminal_run":
            cmd = str(args.get("command", ""))
            approved = bool(args.get("approved", False))
            return self.term.run(cmd, approved=approved)

        return {"ok": False, "error": "unknown_tool", "tool": tool_name}

    def _ollama_chat(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]]) -> Dict[str, Any]:
        url: str = f"{self.ollama_base}/api/chat"
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "stream": False,
        }
        r: requests.Response = requests.post(url, json=cast(Any, payload), timeout=60)
        r.raise_for_status()
        return r.json()

    def run(self, user_message: str, system_prompt: str, max_steps: int = 10) -> Dict[str, Any]:
        tools: List[Dict[str, Any]] = self._tools_schema()

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        step: int = 0
        for step in range(max_steps):
            resp: Dict[str, Any] = self._ollama_chat(messages, tools)

            msg_raw: Any | None = resp.get("message")
            if isinstance(msg_raw, dict):
                msg: Dict[str, Any] = cast(Dict[str, Any], msg_raw)
            else:
                msg = {}
            messages.append(msg)

            tool_calls_raw: Any | None = msg.get("tool_calls")
            if isinstance(tool_calls_raw, list):
                tool_calls_list: List[Dict[str, Any]] = []
                for item in cast(List[Any], tool_calls_raw):
                    if isinstance(item, dict):
                        tool_calls_list.append(cast(Dict[str, Any], item))
                tool_calls: List[Dict[str, Any]] = tool_calls_list
            else:
                tool_calls: List[Dict[str, Any]] = []

            if tool_calls:
                for tc in tool_calls:
                    fn_raw: Any | None = tc.get("function")
                    fn: Dict[str, Any] = cast(Dict[str, Any], fn_raw) if isinstance(fn_raw, dict) else {}
                    name: Any | None = fn.get("name")
                    args_raw: Any | None = fn.get("arguments")
                    args: Dict[str, Any] = {}

                    if isinstance(args_raw, dict):
                        args = cast(Dict[str, Any], args_raw)
                    else:
                        # sometimes args can come as a JSON string; normalize
                        try:
                            parsed = json.loads(str(args_raw))
                            if isinstance(parsed, dict):
                                args = cast(Dict[str, Any], parsed)
                            else:
                                args = {"_raw": parsed}
                        except Exception:
                            args = {"_raw": str(args_raw)}

                    result: Dict[str, Any] = self._dispatch(str(name), args)

                    # Ollama expects tool messages like:
                    # { "role":"tool", "tool_name":"fn", "content":"..." }
                    messages.append(
                        {"role": "tool", "tool_name": str(name), "content": json.dumps(result, ensure_ascii=False)}
                    )
                # continue outer loop to get next assistant message
                continue

            # No tool calls -> final answer
            return {"ok": True, "reply": msg.get("content", ""), "steps": step + 1}

        return {"ok": False, "error": "max_steps_exceeded"}
