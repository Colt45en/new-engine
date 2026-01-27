#!/usr/bin/env python3
"""Minimal WE Server - clean, no corruption risk."""

from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="WE Server", version="1.0")

class Request(BaseModel):
    data: str

@app.get("/health")
def health():
    return {"ok": True, "status": "WE server ready"}

@app.post("/we/encode")
def encode(req: Request) -> dict[str, str]:
    return {"result": "ok", "payload": req.data}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8081)
