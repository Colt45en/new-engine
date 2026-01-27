from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from .runtime import NexusRuntime, RuntimeConfig
from .eventbus import EventBus
from .persistence import SQLiteStore


class ObserverSet(BaseModel):
    x: float
    y: float
    z: float


class StepReq(BaseModel):
    n: int = Field(default=1, ge=1, le=10000)



class CreateWorldReq(BaseModel):
    name: str
    regions: int = Field(default=5, ge=1, le=100)
    chars: int = Field(default=15, ge=1, le=500)
    center_chunk: str = Field(default="C_0_0")


class SpawnWorldReq(BaseModel):
    name: str
    regions: int = Field(default=5, ge=1, le=100)
    chars: int = Field(default=15, ge=1, le=500)


def create_app(*, seed: int = 12345, log_path: Optional[str] = None, store_path: Optional[str] = None, run_id: Optional[str] = None) -> FastAPI:
    bus = EventBus()
    cfg = RuntimeConfig(seed=seed, log_path=log_path, store_path=store_path, run_id=run_id)
    rt = NexusRuntime(cfg, event_bus=bus)

    app = FastAPI(title="Nexus Prototype API", version="0.3.0")

    @app.on_event("shutdown")
    def _shutdown():
        rt.close()

    @app.get("/health")
    def health() -> Dict[str, Any]:
        return {"ok": True}

    @app.get("/status")
    def status() -> Dict[str, Any]:
        return rt.status()

    @app.post("/observer")
    def set_observer(req: ObserverSet) -> Dict[str, Any]:
        return rt.set_observer(req.x, req.y, req.z)

    @app.post("/step")
    def step(req: StepReq) -> Dict[str, Any]:
        return rt.step(req.n)

    @app.post("/worlds/spawn")
    def spawn_world(req: SpawnWorldReq) -> Dict[str, Any]:
        return rt.spawn_world(req.name, num_regions=req.regions, num_characters=req.chars)


# -----------------------
# Advanced World API (NovaSynapse + Thermo)
# -----------------------
@app.post("/api/worlds/create")
def api_create_world(req: CreateWorldReq) -> Dict[str, Any]:
    res = rt.spawn_world(req.name, num_regions=req.regions, num_characters=req.chars)
    if not res.get("ok"):
        return res
    w = res["world"]
    b = w.get("bundle")
    return {
        "ok": True,
        "world": {
            "id": w["world_id"],
            "name": w["world_name"],
            "biome": (b["biome"] if b else None),
            "story_beats": (b["story_beats"] if b else []),
            "chunks": (b["chunks"] if b else 0),
            "metrics": (b["metrics"] if b else {}),
            "bundle": b,
        },
    }

@app.get("/api/worlds")
def api_list_worlds() -> Dict[str, Any]:
    worlds = [w.to_dict() for w in rt.worlds.values()]
    for wd in worlds:
        b = rt.get_world_bundle(wd["world_id"])
        if b:
            wd["bundle"] = b
    return {"count": len(worlds), "worlds": worlds}

@app.get("/api/worlds/{world_id}")
def api_get_world(world_id: str) -> Dict[str, Any]:
    w = rt.worlds.get(world_id)
    if not w:
        raise HTTPException(status_code=404, detail="world not found")
    out = w.to_dict()
    b = rt.get_world_bundle(world_id)
    if b:
        out["bundle"] = b
    return out

    @app.get("/worlds")
    def list_worlds() -> Dict[str, Any]:
        return {"count": len(rt.worlds), "worlds": [w.to_dict() for w in rt.worlds.values()]}

    @app.get("/chunks")
    def list_chunks() -> List[Dict[str, Any]]:
        return rt.list_chunks()

    @app.get("/chunks/{chunk_id}/meta")
    def chunk_meta(chunk_id: str) -> Dict[str, Any]:
        meta = rt.chunk_metadata(chunk_id)
        if not meta:
            raise HTTPException(status_code=404, detail="chunk metadata not generated yet")
        return meta

    @app.get("/agents")
    def list_agents(chunk_id: Optional[str] = None) -> List[Dict[str, Any]]:
        return rt.list_agents(chunk_id=chunk_id)

    @app.get("/logs")
    def logs(n: int = 100) -> List[Dict[str, Any]]:
        return rt.logs_tail(n)
    # -----------------------
    # Gateway ingestion (NovaOmega etc.)
    # -----------------------
    @app.post("/api/gateway")
    @app.post("/gateway")
    def gateway(body: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
        # accept either single event or batch wrapper; runtime handles validation + proof-chain
        return rt.ingest_gateway(body)


    @app.get("/snapshot")
    def snapshot() -> Dict[str, Any]:
        return rt.export_snapshot()

    # -----------------------
    # Event streaming (SSE)
    # -----------------------
    @app.get("/events")
    async def events(last_id: int = Query(default=0, ge=0)) -> StreamingResponse:
        """
        Server-Sent Events stream.
        - If persistence is enabled, backfills from SQLite after last_id, then streams live.
        """
        async def gen():
            # Backfill from db first (ordered)
            if rt.store and rt.run:
                back = rt.store.read_events(rt.run.run_id, after_id=last_id, limit=2000)
                for ev in back:
                    yield bus.sse_format(bus_event_from_db(ev))

            # Live stream
            async for ev in bus.subscribe():
                # if the client requested ordering, only send events with id > last_id when ids exist
                if last_id and ev.id and ev.id <= last_id:
                    continue
                yield bus.sse_format(ev)

        return StreamingResponse(gen(), media_type="text/event-stream")

    def bus_event_from_db(ev: Dict[str, Any]):
        from .eventbus import BusEvent
        return BusEvent(id=int(ev["id"]), t=float(ev["t"]), type=str(ev["type"]), data=dict(ev["data"]))

    # -----------------------
    # Persistence: runs + trace
    # -----------------------
    @app.get("/runs")
    def runs(limit: int = 50) -> List[Dict[str, Any]]:
        if not rt.store:
            raise HTTPException(status_code=400, detail="persistence not enabled (start server with --store)")
        return [r.__dict__ for r in rt.store.list_runs(limit=limit)]

    @app.get("/runs/{run_id}/trace")
    def run_trace(run_id: str) -> List[Dict[str, Any]]:
        if not rt.store:
            raise HTTPException(status_code=400, detail="persistence not enabled (start server with --store)")
        run = rt.store.get_run(run_id)
        if not run:
            raise HTTPException(status_code=404, detail="run not found")
        return rt.store.read_commands(run_id)

    return app
