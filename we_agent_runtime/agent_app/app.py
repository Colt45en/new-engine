from __future__ import annotations
from typing import Any, Dict
from fastapi import FastAPI
from pydantic import BaseModel
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from agent_core.tracing import init_tracing
from agent_core.models import EchoModel
from agent_core.tools import default_tools
from agent_core.agent import SimpleAgent
from we_agent_runtime.agent_app.agent_core.types import AgentResult

init_tracing("we_agent_app")
app = FastAPI(title="WE Agent (offline)", version="0.1.0")
FastAPIInstrumentor.instrument_app(app)
agent = SimpleAgent(llm=EchoModel(), tools=default_tools())


class RunReq(BaseModel):
    input: str


class RunResp(BaseModel):
    answer: str


@app.post("/run", response_model=RunResp)
def run(req: RunReq) -> RunResp:
    res: AgentResult = agent.run(req.input)
    return RunResp(answer=res.answer)


# Small helper endpoint used by integration tests to exercise graph_builder
@app.get("/internal/graph-from-chunks")
def graph_from_chunks_example():
    """Return a tiny graph built from example chunks using the project's graph_builder if available."""
    try:
        from backend.app.graph_builder import build_graph_from_chunks
    except Exception as exc: Exception:
        return {"ok": False, "error": str(exc)}

    chunks: list[dict[str, str]] = [
        {"id": "c1", "text": "A small village by a river."},
        {"id": "c2", "text": "There is a mill and a bridge."},
    ]
    g: Dict[str, Any] = build_graph_from_chunks(chunks)
    return {"ok": True, "schema_version": g.get("schema_version"), "nodes": len(g.get("nodes", []))}
