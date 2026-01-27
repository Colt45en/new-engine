"""WebSocket connection manager with bi-directional control and event streaming"""

from typing import Dict, Set, List, Any, Optional, TypedDict

from sqlalchemy.orm.session import Session
from app.policy import PolicyCheckResult
from fastapi import WebSocket
import json
import asyncio
from collections import deque
import hashlib
from app.database import SessionLocal, World
from app.policy import policy_registry, PolicyDecision

class PolicyContext(TypedDict):
    client_id: str
    command: Optional[str]
    params: Dict[str, Any]

class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_sessions: Dict[str, Set[str]] = {}
        self.event_queue: deque[Dict[str, Any]] = deque()  # Ordered event stream
        self.event_id_counter: int = 0
        self.simulation_tick: int = 0
        self.state_hashes: List[str] = []  # Hashes for replay verification
        self.replay_mode: bool = False
        self.replay_hashes: List[str] = []  # Hashes to verify against during replay
        self.current_run_id: Optional[str] = None

    async def connect(self, client_id: str, websocket: WebSocket) -> None:
        """Connect a new WebSocket client"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        if client_id not in self.user_sessions:
            self.user_sessions[client_id] = set()

    def disconnect(self, client_id: str) -> None:
        """Disconnect a WebSocket client"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def broadcast(self, message: Dict[str, Any]) -> None:
        """Broadcast a message to all connected clients"""
        for connection: WebSocket in self.active_connections.values():
            try:
                await connection.send_json(message)
            except Exception as e: Exception:
                # continue broadcasting to other clients even if one fails
                print(f"Error broadcasting message: {e}")

    async def send_personal(self, client_id: str, message: Dict[str, Any]) -> None:
        """Send a message to a specific client"""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e: Exception:
                print(f"Error sending personal message: {e}")

    async def emit_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Emit an ordered event to all clients"""
        self.event_id_counter += 1
        event: Dict[str, Any] = {
            "id": self.event_id_counter,
            "type": event_type,
            "data": data
        }
        self.event_queue.append(event)
        await self.broadcast(event)

    def compute_state_hash(self) -> str:
        """Compute a hash of the current simulation state for replay verification"""
        db: Session = SessionLocal()
        try:
            worlds: List[World] = db.query(World).filter(World.is_active == True).all()
            # Normalize fields to JSON-serializable primitives and use explicit typing
            world_data: List[Dict[str, Any]] = [{
                "id": str(w.id),
                "name": w.name or "",
                "description": w.description or ""
            } for w: World in worlds]
            state: Dict[str, Any] = {
                "tick": int(self.simulation_tick),
                "worlds": world_data
            }
            # default=str guards against any remaining non-serializable primitives
            state_str: str = json.dumps(state, sort_keys=True, default=str)
            return hashlib.sha256(state_str.encode()).hexdigest()
        finally:
            db.close()

    async def record_state_hash(self) -> None:
        """Record the current state hash"""
        current_hash: str = self.compute_state_hash()
        self.state_hashes.append(current_hash)
        if self.replay_mode and len(self.state_hashes) <= len(self.replay_hashes):
            expected_hash: str = self.replay_hashes[len(self.state_hashes) - 1]
            if current_hash != expected_hash:
                await self.emit_event("replay_drift_detected", {
                    "tick": self.simulation_tick,
                    "expected": expected_hash,
                    "actual": current_hash
                })

    async def start_replay(self, original_hashes: List[str]) -> None:
        """Start replay mode with original hashes for verification"""
        self.replay_mode = True
        self.replay_hashes = original_hashes
        self.simulation_tick = 0
        self.worlds = {}
        self.state_hashes = []  # Reset for replay
        await self.emit_event("replay_started", {"total_hashes": len(original_hashes)})

    async def get_events_since(self, last_id: int) -> List[Dict[str, Any]]:
        """Get events since a given ID for backfill"""
        return [event for event: Dict[str, Any] in self.event_queue if event["id"] > last_id]

    async def handle_command(self, client_id: str, command: str | None, params: Dict[str, Any]) -> None:
        """Handle incoming control commands"""
        if not command:
            await self.send_personal(client_id, {"type": "error", "message": "Command required"})
            return
        
        # Extract user tokens (from params or default)
        user_tokens = params.get("user_tokens", [])
        
        # Policy check
        context: PolicyContext = {
            "client_id": client_id,
            "command": command,
            "params": params
        }
        # convert TypedDict -> plain dict to satisfy check_policy signature (Dict[str, Any])
        policy_result: PolicyCheckResult = policy_registry.check_policy(command, dict(context), user_tokens)
        
        # Emit policy decision event
        await self.emit_event("policy_decision", {
            "action": command,
            "decision": policy_result.decision.value,
            "risk_tier": policy_result.risk_tier.value,
            "reason": policy_result.reason,
            "client_id": client_id
        })
        
        if policy_result.decision == PolicyDecision.DENY:
            await self.send_personal(client_id, {
                "type": "command_result", 
                "command": command, 
                "status": "denied", 
                "reason": policy_result.reason,
                "required_tokens": policy_result.required_tokens
            })
            return
        
        if policy_result.decision == PolicyDecision.REQUIRE_APPROVAL:
            # For now, deny; in real system, queue for approval
            await self.send_personal(client_id, {
                "type": "command_result", 
                "command": command, 
                "status": "requires_approval", 
                "reason": "Action requires manual approval"
            })
            return
        if command == "spawn_world":
            world_name = params.get("name", "Unnamed")
            description = params.get("description", "")
            db: Session = SessionLocal()
            try:
                # Generate world_id
                existing_count: int = db.query(World).count()
                world_id: str = f"world_{existing_count + 1}"
                
                new_world = World(
                    id=world_id,
                    name=world_name,
                    description=description
                )
                db.add(new_world)
                db.commit()
                
                created_at: str = ""
                created_at_val: Any | None = getattr(new_world, "created_at", None)
                if created_at_val is not None:
                    created_at = created_at_val.isoformat()
                world_data: Dict[str, str] = {
                    "id": world_id,
                    "name": world_name,
                    "description": description,
                    "created_at": created_at
                }
                await self.emit_event("world_spawned", {"world": world_data})
                await self.send_personal(client_id, {"type": "command_result", "command": command, "status": "success", "world_id": world_id})
            finally:
                db.close()
        
        elif command == "step_simulation":
            n_steps = params.get("n", 1)
            for _: int in range(n_steps):
                self.simulation_tick += 1
                await self.record_state_hash()
                await self.emit_event("tick", {"tick": self.simulation_tick})
                # Simulate some activity
                await asyncio.sleep(0.1)  # Simulate processing time
            await self.send_personal(client_id, {"type": "command_result", "command": command, "status": "success", "new_tick": self.simulation_tick})
        
        elif command == "list_worlds":
            db: Session = SessionLocal()
            try:
                worlds: List[World] = db.query(World).filter(World.is_active == True).all()
                worlds_list: List[Dict[str, str]] = [{
                    "id": w.id,
                    "name": w.name,
                    "description": w.description,
                    "created_at": w.created_at.isoformat()
                } for w: World in worlds]
                await self.send_personal(client_id, {"type": "worlds_list", "worlds": worlds_list})
            finally:
                db.close()
        
        elif command == "start_replay":
            original_hashes = params.get("hashes", [])
            await self.start_replay(original_hashes)
            await self.send_personal(client_id, {"type": "command_result", "command": command, "status": "success"})
        
        elif command == "get_hashes":
            await self.send_personal(client_id, {"type": "hashes", "hashes": self.state_hashes})
        
        elif command == "get_policy_bundle":
            risk_tier_str: Any | None = params.get("risk_tier")
            risk_tier = None
            if risk_tier_str:
                try:
                    from app.policy import RiskTier
                    risk_tier = RiskTier(risk_tier_str)
                except ValueError:
                    await self.send_personal(client_id, {"type": "error", "message": f"Invalid risk tier: {risk_tier_str}"})
                    return
            bundle: Dict[str, Any] = policy_registry.get_policy_bundle(risk_tier)
            await self.send_personal(client_id, {"type": "policy_bundle", "bundle": bundle})
        
        else:
            await self.send_personal(client_id, {"type": "command_result", "command": command, "status": "unknown_command"})

    async def handle_message(self, client_id: str, data: Dict[str, Any]) -> None:
        """Handle incoming WebSocket messages"""
        message_type: Any | None = data.get("type")
        
        if message_type == "command":
            command: Any | None = data.get("command")
            params = data.get("params", {})
            await self.handle_command(client_id, command, params)
        
        elif message_type == "world:update":
            await self.emit_event("world_update", data)
        elif message_type == "entity:create":
            await self.emit_event("entity_created", data)
        elif message_type == "entity:delete":
            await self.emit_event("entity_deleted", data)
        elif message_type == "vision:mirror":
            await self.emit_event("vision_mirror", data)
        elif message_type == "script:execute":
            # Handle script execution
            result: Dict[str, str] = {"type": "script:result", "status": "executed"}
            await self.send_personal(client_id, result)
        else:
            print(f"Unknown message type: {message_type}")

# Global connection manager instance
manager = ConnectionManager()
