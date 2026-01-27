"""
WebSocket Protocol Definition

Message Format:
{
  "type": "message_type",
  "timestamp": "ISO8601 timestamp",
  "client_id": "unique_client_identifier",
  "payload": {
    // Message-specific data
  }
}

Message Types:
- world:update - World state has been updated
- entity:create - New entity created
- entity:delete - Entity deleted
- entity:update - Entity properties changed
- script:execute - Execute a script on entity
- script:result - Script execution result
- vision:mirror - Update mirror rendering view
- heartbeat - Keep-alive message
"""

from typing import Dict, Any

# World Update Message
WORLD_UPDATE_SCHEMA: Dict[str, Any] = {
    "type": "world:update",
    "payload": {
        "world_id": "str",
        "changes": {
            "name": "str",  # optional
            "description": "str",  # optional
            "metadata": "dict",  # optional
        }
    }
}

# Entity Create Message
ENTITY_CREATE_SCHEMA: Dict[str, Any] = {
    "type": "entity:create",
    "payload": {
        "world_id": "str",
        "name": "str",
        "entity_type": "str",
        "transform": {
            "position": {"x": "float", "y": "float", "z": "float"},
            "rotation": {"x": "float", "y": "float", "z": "float"},
            "scale": {"x": "float", "y": "float", "z": "float"},
        },
        "parent_id": "str | null",
    }
}

# Entity Delete Message
ENTITY_DELETE_SCHEMA: Dict[str, Any] = {
    "type": "entity:delete",
    "payload": {
        "entity_id": "str",
    }
}

# Script Execute Message
SCRIPT_EXECUTE_SCHEMA: Dict[str, Any] = {
    "type": "script:execute",
    "payload": {
        "script_id": "str",
        "entity_id": "str",
        "parameters": "dict",
    }
}

# Vision Mirror Message
VISION_MIRROR_SCHEMA: Dict[str, Any] = {
    "type": "vision:mirror",
    "payload": {
        "view_id": "str",
        "content": "str | base64",
        "metadata": "dict",
    }
}
