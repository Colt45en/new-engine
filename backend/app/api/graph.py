"""Graph-builder API: build graphs from retrieved chunks and provide a bridge into /we/encode"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel
from app.graph_builder import build_graph_from_chunks, synthesize_we_payload

router = APIRouter()


class ChunkIn(BaseModel):
    chunk_id: str
    source: str | None = None
    text: str


class GraphBuildIn(BaseModel):
    chunks: List[ChunkIn]


@router.post("/graph/build")
async def graph_build(payload: GraphBuildIn) -> Dict[str, Any]:
    try:
        chunks: List[Dict[str, Any]] = [c.dict() for c: ChunkIn in payload.chunks]
        graph: Dict[str, Any] = build_graph_from_chunks(chunks)
        return graph
    except Exception as e: Exception:
        raise HTTPException(status_code=500, detail=str(e))


class WeEncodeFromGraphIn(BaseModel):
    graph: Dict[str, Any]


@router.post("/we/encode-from-graph")
async def we_encode_from_graph(payload: WeEncodeFromGraphIn) -> Dict[str, Any]:
    graph: Dict[str, Any] = payload.graph
    we_payload: Dict[str, Any] = synthesize_we_payload(graph)
    # For MVP, call into the existing encode pipeline if available; otherwise return we_payload
    # The real /we/encode endpoint will accept the same shape — so returning the payload is fine for now
    return {"we_payload": we_payload}
