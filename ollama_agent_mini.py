#!/usr/bin/env python3
"""Minimal Ollama Agent - clean, no corruption risk."""

from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Ollama Agent", version="1.0")

class AskRequest(BaseModel):
    message: str

@app.get("/health")
def health():
    return {"ok": True, "status": "Ollama agent ready"}

@app.post("/ask")
def ask(req: AskRequest):
    return {"ok": True, "reply": "Hello from agent!", "steps": 1}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8090)
