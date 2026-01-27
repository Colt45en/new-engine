# we_server/app.py
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import torch


# -----------------------------
# Replace these imports with YOUR real modules
# Example assumes you have WE-v1 model code available in python path:
#   from world_engine_tg_gat import WorldEngineTG_GAT
# -----------------------------
try:
    from world_engine_tg_gat import WorldEngineTG_GAT  # type: ignore
except Exception:
    WorldEngineTG_GAT = None  # allows a fallback stub


app = FastAPI(title="World Engine Server (WE-v1)", version="1.0")


class WEEncodeRequest(BaseModel):
    # Minimal required fields for WE-v1
    tok_ids: List[List[int]] = Field(..., description="Token ids [B,N]")
    pos_ids: List[List[int]] = Field(..., description="Pos ids [B,N]")
    feat_rows: List[List[List[float]]] = Field(..., description="Features [B,N,K]")
    lengths: List[int] = Field(..., description="Lengths [B]")

    # Global batched edges (optional)
    edge_index: Optional[List[List[int]]] = Field(default=None, description="Edge index [2,E]")
    edge_type: Optional[List[int]] = Field(default=None, description="Edge type [E]")

    # Model config
    vocab_size: int = Field(default=1000)
    d_model: int = Field(default=256)
    k_feats: int = Field(default=12)
    n_pos: int = Field(default=20)
    n_rels: int = Field(default=8)

    # behavior
    device: str = Field(default="cpu", description="cpu or cuda")


class WEEncodeResponse(BaseModel):
    z: List[List[float]]
    feat_hat: List[List[float]]
    role_logits: List[List[List[float]]]
    mask: List[List[bool]]


def _ensure_edges(device: torch.device, B: int, N: int, edge_index, edge_type):
    """
    Accepts None or empty edges and returns valid tensors.
    """
    if edge_index is None or edge_type is None:
        ei = torch.zeros((2, 0), dtype=torch.long, device=device)
        et = torch.zeros((0,), dtype=torch.long, device=device)
        return ei, et

    if not isinstance(edge_index, list) or len(edge_index) != 2:
        raise ValueError("edge_index must be shape [2,E] list")
    if len(edge_index[0]) != len(edge_index[1]):
        raise ValueError("edge_index rows must have same length")
    E: int = len(edge_index[0])
    if not isinstance(edge_type, list) or len(edge_type) != E:
        raise ValueError("edge_type length must match E")

    ei = torch.tensor(edge_index, dtype=torch.long, device=device)
    et = torch.tensor(edge_type, dtype=torch.long, device=device)
    return ei, et


def _load_model(req: WEEncodeRequest):
    """
    Loads WE model. In real use, keep it global + cached.
    """
    if WorldEngineTG_GAT is None:
        return None

    m = WorldEngineTG_GAT(
        vocab_size=req.vocab_size,
        d_model=req.d_model,
        k_feats=req.k_feats,
        n_pos=req.n_pos,
        n_rels=req.n_rels,
    )
    m.eval()
    return m


@app.get("/health")
def health():
    return {"ok": True, "status": "WE server ready"}


@app.get("/we/version")
def version():
    we_available: bool = WorldEngineTG_GAT is not None
    return {
        "version": "1.0",
        "model": "WorldEngineTG_GAT",
        "we_available": we_available,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
    }


@app.post("/we/encode", response_model=WEEncodeResponse)
def we_encode(req: WEEncodeRequest) -> WEEncodeResponse:
    device = torch.device(req.device)

    tok = torch.tensor(req.tok_ids, dtype=torch.long, device=device)
    pos = torch.tensor(req.pos_ids, dtype=torch.long, device=device)
    feat = torch.tensor(req.feat_rows, dtype=torch.float32, device=device)
    lengths = torch.tensor(req.lengths, dtype=torch.long, device=device)

    B = tok.shape[0]
    N = tok.shape[1]

    try:
        ei, et = _ensure_edges(device, B, N, req.edge_index, req.edge_type)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"bad edges: {str(e)}")

    model = _load_model(req)

    # --- Fallback stub if model not available ---
    if model is None:
        # Deterministic stub so the pipeline is testable even before wiring real WE
        z_dim = 32
        z = torch.zeros((B, z_dim), dtype=torch.float32, device=device)
        feat_hat = torch.zeros((B, req.k_feats), dtype=torch.float32, device=device)
        role_logits = torch.zeros((B, N, 3), dtype=torch.float32, device=device)
        mask = torch.arange(N, device=device).unsqueeze(0) < lengths.unsqueeze(1)
        return WEEncodeResponse(
            z=z.cpu().tolist(),
            feat_hat=feat_hat.cpu().tolist(),
            role_logits=role_logits.cpu().tolist(),
            mask=mask.cpu().tolist(),
        )

    with torch.no_grad():
        out = model(tok, pos, feat, lengths, ei, et)

    return WEEncodeResponse(
        z=out["z"].cpu().tolist(),
        feat_hat=out["feat_hat"].cpu().tolist(),
        role_logits=out["role_logits"].cpu().tolist(),
        mask=out["mask"].cpu().tolist(),
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)
