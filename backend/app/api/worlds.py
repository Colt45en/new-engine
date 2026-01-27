"""World management endpoints"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any, NoReturn
from pydantic import BaseModel
from datetime import datetime
import uuid
from app.nexus_proto.advanced_worldgen import AdvancedWorldPipeline, WorldBundle
from app.nexus_proto.streaming import StreamingManager
from app.nexus_proto.integration import StreamingAwareWorldGenerator, WorldBuilderStub
from app.nexus_proto.agents import AgentFactory
from app.websockets.manager import manager as event_manager

router = APIRouter()

# Initialize the advanced world generation pipeline
streaming_manager = StreamingManager()
world_builder = WorldBuilderStub(seed=12345)
agent_factory = AgentFactory(seed=12345)
world_integrator = StreamingAwareWorldGenerator(
    streaming_manager=streaming_manager,
    world_builder=world_builder,
    agent_factory=agent_factory,
    seed=12345
)
advanced_pipeline = AdvancedWorldPipeline(
    seed=12345,
    streaming=streaming_manager,
    integrator=world_integrator
)

# In-memory storage for worlds (in production, use database)
worlds_storage: Dict[str, Dict[str, Any]] = {}

class World(BaseModel):
    id: str
    name: str
    description: str
    created_at: str
    biome: Optional[str] = None
    seed: Optional[int] = None
    chunks: Optional[int] = None  # Number of chunks
    metrics: Optional[Dict[str, Any]] = None
    bundle: Optional[Dict[str, Any]] = None  # New field for advanced world bundle
    
    class Config:
        from_attributes = True

class WorldCreate(BaseModel):
    name: str
    description: str
    seed: Optional[int] = None
    center_chunk: str = "C_0_0"  # New field for center chunk

@router.get("/", response_model=List[World])
async def list_worlds() -> List[World]:
    """List all worlds"""
    worlds: List[World] = []
    for world_id, world_data in worlds_storage.items():
        worlds.append(World(
            id=world_id,
            name=world_data.get("name", ""),
            description=world_data.get("description", ""),
            created_at=world_data.get("created_at", "2024-01-22T00:00:00Z"),
            biome=world_data.get("biome"),
            seed=world_data.get("seed"),
            chunks=world_data.get("chunks"),
            metrics=world_data.get("metrics"),
            bundle=world_data.get("bundle")
        ))
    return worlds

@router.post("/", response_model=World)
async def create_world(world: WorldCreate) -> World:
    """Create a new world using advanced AI generation"""
    world_id = str(uuid.uuid4())
    
    # Generate world using advanced AI systems (9-chunk bundle)
    bundle: WorldBundle = advanced_pipeline.build_world_chunks(
        world_id=world_id,
        world_name=world.name,
        center_chunk=world.center_chunk
    )
    
    # Emit world creation event
    await event_manager.emit_event("world.created", {
        "world_id": world_id,
        "name": world.name,
        "biome": bundle.primary_biome.value,
        "chunks": len(bundle.chunks),
        "metrics": bundle.metrics
    })
    
    # Create response with generated data
    world_data: Dict[str, Any] = {
        "id": world_id,
        "name": world.name,
        "description": world.description,
        "created_at": datetime.now().isoformat() + "Z",
        "biome": bundle.primary_biome.value,
        "seed": world.seed,
        "chunks": len(bundle.chunks),
        "metrics": bundle.metrics,
        "bundle": bundle.to_dict()
    }
    
    # Store in memory
    worlds_storage[world_id] = world_data
    
    return World(**world_data)

@router.get("/{world_id}", response_model=World)
async def get_world(world_id: str) -> World:
    """Get a specific world"""
    world_data: Dict[str, Any] | None = worlds_storage.get(world_id)
    if not world_data:
        raise HTTPException(status_code=404, detail="World not found")
    
    return World(
        id=world_id,
        name=world_data.get("name", ""),
        description=world_data.get("description", ""),
        created_at=world_data.get("created_at", "2024-01-22T00:00:00Z"),
        biome=world_data.get("biome"),
        seed=world_data.get("seed"),
        chunks=world_data.get("chunks"),
        metrics=world_data.get("metrics"),
        bundle=world_data.get("bundle")
    )

@router.put("/{world_id}", response_model=World)
async def update_world(world_id: str, world: WorldCreate) -> NoReturn:
    """Update a world"""
    # TODO: Implement world update
    raise HTTPException(status_code=404, detail="World not found")

@router.delete("/{world_id}")
async def delete_world(world_id: str) -> dict[str, str]:
    """Delete a world"""
    # TODO: Implement world deletion
    return {"status": "deleted", "world_id": world_id}
