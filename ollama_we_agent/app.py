# app.py
from __future__ import annotations

import os
from typing import Dict
from typing import Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent import OllamaAgent

app = FastAPI(title="Free Ollama Agent (Docs + WE + Terminal)")

agent = OllamaAgent(
    model=os.getenv("OLLAMA_MODEL", "qwen3"),
    ollama_base=os.getenv("OLLAMA_BASE", "http://localhost:11434"),
    kb_dir=os.getenv("KB_DIR", "kb"),
    term_cwd=os.getenv("TERM_CWD", "."),
    we_http_base=os.getenv("WE_HTTP", "http://localhost:8081"),
)

DEFAULT_SYSTEM = """You are an AI operator for a local dev machine + a World Engine runtime.

Rules:
- Use docs_search for doc-grounded claims. Cite as [n] doc_id#chunkX.
- Use terminal_run ONLY if the user explicitly approves the exact command (approved=true).
  If not approved, ask for approval and show the exact command you want to run.
- Run ONE terminal command at a time. Never chain commands.

**WE-v1 Encoding Schema** (if using we_encode):
  Required: tok_ids (int[B][N]), pos_ids (int[B][N]), feat_rows (float[B][N][K]), lengths (int[B])
  Optional: edge_index (int[2][E]), edge_type (int[E])
  Returns: z (float[B][D]), feat_hat (float[B][K]), role_logits (float[B][N][3]), mask (bool[B][N])
  If needed, ask user for: batch size B, sequence length N, feature dim K.

- Keep answers precise and actionable.
"""

class AskRequest(BaseModel):
    message: str = Field(..., min_length=1)
    system_prompt: str = Field(default=DEFAULT_SYSTEM)
    max_steps: int = Field(default=10, ge=1, le=30)

@app.get("/health")
def health():
    return {"ok": True, "status": "Ollama agent ready"}

@app.post("/ask")
def ask(req: AskRequest) -> Dict[str, Any]:
    try:
        out: Dict[str, Any] = agent.run(req.message, system_prompt=req.system_prompt, max_steps=req.max_steps)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if not out.get("ok"):
        raise HTTPException(status_code=400, detail=out)

    return out
