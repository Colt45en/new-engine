"""
Shared type definitions for World Engine
Used across backend (Python) and frontend (TypeScript)
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class EntityType(str, Enum):
    """Entity type enumeration"""
    GAME_OBJECT = "game_object"
    CHARACTER = "character"
    ITEM = "item"
    ENVIRONMENT = "environment"
    LIGHT = "light"
    CAMERA = "camera"

class MessageType(str, Enum):
    """WebSocket message types"""
    WORLD_UPDATE = "world:update"
    ENTITY_CREATE = "entity:create"
    ENTITY_DELETE = "entity:delete"
    ENTITY_UPDATE = "entity:update"
    SCRIPT_EXECUTE = "script:execute"
    SCRIPT_RESULT = "script:result"
    VISION_MIRROR = "vision:mirror"
    HEARTBEAT = "heartbeat"

@dataclass
class Vector3:
    """3D vector representation"""
    x: float
    y: float
    z: float

@dataclass
class Transform:
    """Entity transform (position, rotation, scale)"""
    position: Vector3
    rotation: Vector3
    scale: Vector3

@dataclass
class EntityData:
    """Entity data structure"""
    id: str
    world_id: str
    name: str
    entity_type: EntityType
    transform: Transform
    parent_id: Optional[str] = None
    metadata: Optional[Dict] = None

@dataclass
class WorldData:
    """World data structure"""
    id: str
    name: str
    description: str
    created_at: str
    entities: List[EntityData]

@dataclass
class WebSocketMessage:
    """Base WebSocket message structure"""
    type: MessageType
    timestamp: str
    client_id: str
    payload: Dict
