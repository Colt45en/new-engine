from __future__ import annotations
import math
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict
from we_agent_runtime.agent_app.agent_core.tracing import span


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    func: Callable[..., Any]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name]

    def list(self) -> Dict[str, Tool]:
        return dict(self._tools)

    def call(self, name: str, **kwargs) -> Any:
        tool: Tool = self.get(name)
        with span("tool.call", {"tool.name": name, **{f"tool.arg.{k}": str(v) for k, v in kwargs.items()}}):
            return tool.func(**kwargs)


def default_tools() -> ToolRegistry:
    reg = ToolRegistry()

    def now_ms() -> int:
        return int(time.time() * 1000)

    def safe_eval(expr: str) -> float:
        allowed = {
            "pi": math.pi, "e": math.e,
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "sqrt": math.sqrt, "log": math.log, "exp": math.exp,
            "abs": abs
        }
        code: CodeType = compile(expr, "<expr>", "eval")
        for name: str in code.co_names:
            if name not in allowed:
                raise ValueError(f"Disallowed name: {name}")
        return float(eval(code, {"__builtins__": {}}, allowed))

    reg.register(Tool(
        name="time_now_ms",
        description="Returns current epoch time in milliseconds.",
        func=now_ms
    ))
    reg.register(Tool(
        name="math_eval",
        description="Evaluate a restricted math expression (sin, cos, sqrt, log, etc).",
        func=safe_eval
    ))
    return reg
