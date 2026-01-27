"""Main FastAPI application entry point"""

from fastapi import FastAPI, WebSocket
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
import asyncio
import json
from typing import AsyncGenerator, List, Dict, Any

# Load environment variables
load_dotenv()

class Manager:
    def __init__(self) -> None:
        self.events: List[Dict[str, Any]] = []
        self.event_id_counter: int = 0

    async def get_events_since(self, last_id: int) -> List[Dict[str, Any]]:
        return [event for event in self.events if event.get('id', 0) > last_id]

manager = Manager()

app = FastAPI(
    title="World Engine IDE API",
    description="Full-stack world engine with games, stories, math, and language support",
    version="0.1.0"
)

# CORS Middleware
allowed_origins: list[str] = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from app.api import health, worlds, entities, scripts, gateway, graph

# Include routers
app.include_router(health.router)
app.include_router(worlds.router, prefix="/api/worlds", tags=["worlds"])
app.include_router(entities.router, prefix="/api/entities", tags=["entities"])
app.include_router(scripts.router, prefix="/api/scripts", tags=["scripts"])
app.include_router(gateway.router, tags=["gateway"])
app.include_router(graph.router, prefix="/api/graph", tags=["graph"])

from fastapi.responses import StreamingResponse

# WebSocket endpoint
from app.websockets import ws_handler

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str) -> None:
    """WebSocket endpoint for real-time communication"""
    await ws_handler.handle_connection(websocket, client_id)

@app.get("/events")
async def event_stream(last_id: int = 0) -> StreamingResponse:
    """Server-Sent Events endpoint for ordered event streaming"""
    async def event_generator() -> AsyncGenerator[str, None]:
        # Send backfill events
        backfill_events: List[Dict[str, Any]] = await manager.get_events_since(last_id)
        for event in backfill_events:
            yield f"data: {json.dumps(event)}\n\n"
        
        # Then stream new events
        current_id: int = manager.event_id_counter
        while True:
            if manager.event_id_counter > current_id:
                new_events: List[Dict[str, Any]] = await manager.get_events_since(current_id)
                for event in new_events:
                    yield f"data: {json.dumps(event)}\n\n"
                current_id: int = manager.event_id_counter
            await asyncio.sleep(0.1)  # Poll for new events
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/")
def read_root() -> dict[str, str]:
    """Root endpoint"""
    return {
        "message": "World Engine IDE API",
        "docs": "/docs",
        "version": "0.1.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
