# app.py
from __future__ import annotations

import os
from typing import Dict
from typing import Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent import AgentRuntime

app = FastAPI(
    title="WE Agent Runtime",
    description="AI agent with docs search, World Engine integration, and terminal tool calling"
)

runtime = AgentRuntime(
    kb_dir=os.getenv("KB_DIR", "kb"),
    terminal_cwd=os.getenv("TERM_CWD", "."),
    we_local_mode=os.getenv("WE_LOCAL", "0") == "1",
    we_http_base=os.getenv("WE_HTTP", "http://localhost:8080"),
    model=os.getenv("OPENAI_MODEL"),
)

DEFAULT_SYSTEM = """You are an AI operator for a local developer workstation and a World Engine runtime.

Rules:
- Use docs_search for claims that should be grounded in local docs. Cite as [n] doc_id#chunkX.
- Use terminal_run only if the user explicitly approves the exact command. If not approved, ask for approval.
- When using terminal_run: run one command at a time; never chain commands; keep it safe.
- Use we_encode when the user wants World Engine graph reasoning or narrative generation.
- If unsure, ask clarifying questions.
- Keep responses concise and focused.
"""


class AskRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message/query")
    system_prompt: str = Field(default=DEFAULT_SYSTEM, description="System prompt for the agent")
    max_steps: int = Field(default=10, ge=1, le=30, description="Max agent loop iterations")


class AskResponse(BaseModel):
    ok: bool
    reply: str
    steps: int
    error: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint"""
    return {"status": "healthy", "service": "we-agent-runtime"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    """
    Ask the agent a question.
    
    The agent can:
    - Search your local docs (docs/)
    - Call World Engine for graph reasoning
    - Run terminal commands (with approval)
    """
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY not set. Set it server-side in environment."
        )

    out: Dict[str, Any] = runtime.run(req.message, system_prompt=req.system_prompt, max_steps=req.max_steps)
    
    if not out.get("ok"):
        return AskResponse(
            ok=False,
            reply="",
            steps=0,
            error=out.get("error", "Unknown error")
        )
    
    return AskResponse(
        ok=True,
        reply=out.get("reply", ""),
        steps=out.get("steps", 0)
    )


@app.post("/ask/raw")
def ask_raw(req: AskRequest) -> Dict[str, Any]:
    """Raw JSON response (for debugging)"""
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY not set."
        )

    return runtime.run(req.message, system_prompt=req.system_prompt, max_steps=req.max_steps)


@app.get("/docs/rebuild")
def rebuild_kb():
    """Rebuild the knowledge base index"""
    runtime.kb.build()
    return {"ok": True, "chunks": len(runtime.kb.chunks), "vocab": len(runtime.kb.vocab)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8090)
