"""Gateway ingestion endpoints for external event streams"""

from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, List, Optional, TypedDict, Union

from app.nexus_proto.observation_operator import ObservationResult
from app.nexus_proto.gateway import validate_event, normalize_gateway_payload, ProofState
from app.nexus_proto.observation_operator import ObservationOperator
from app.websockets.manager import manager as event_manager
import time

class ValidationResult(TypedDict):
    valid: bool
    message: Optional[str]

# Global proof state storage (in production, use database)
proof_states: Dict[str, ProofState] = {}
observation_op = ObservationOperator()

router = APIRouter()

@router.post("/gateway")
@router.post("/api/gateway")
async def ingest_gateway_event(
    body: Dict[str, Any] = Body(...),
) -> Union[ValidationResult, Dict[str, List[ValidationResult]]]:
    """
    Ingest external events with proof-chain validation (GWP v1).

    Accepts single events or batch format:
    {
        "stream_type": "novaomega",
        "event_type": "physics.step",
        "ts": 1234567890.123,
        "payload": {...},
        "proof": {
            "seq": 1,
            "prev_hash": "",
            "hash": "sha256..."
        }
    }

    Or batch:
    {
        "batch": [...]
    }

    Returns validation results and emits gateway.event + obs.tier events.
    """
    try:
        # Validate and normalize the payload
        events, mode = normalize_gateway_payload(body)

        if mode == "batch":
            # Batch validation
            results: List[ValidationResult] = []
            for event in events:
                valid, message = validate_event(event, max_age_s=3600)  # 1 hour max age
                validation_result: ValidationResult = {"valid": valid, "message": message}

                if valid:
                    # Emit gateway event
                    await event_manager.emit_event("gateway.event", {
                        "stream_type": event.get("stream_type"),
                        "event_type": event.get("event_type"),
                        "ts": event.get("ts"),
                        "payload": event.get("payload"),
                        "proof": event.get("proof")
                    })

                    # Generate observation tier
                    obs_result: ObservationResult = observation_op.f_obs(event)
                    await event_manager.emit_event("obs.tier", {
                        "tier": obs_result.tier,
                        "f_obs": obs_result.f_obs,
                        "event": event,
                        "ts": time.time()
                    })

                results.append(validation_result)
            return {"batch_results": results}
        else:
            # Single event validation
            event: Dict[str, Any] = events[0]
            valid, message = validate_event(event, max_age_s=3600)
            validation_result: ValidationResult = {"valid": valid, "message": message}

            if valid:
                # Emit gateway event
                await event_manager.emit_event("gateway.event", {
                    "stream_type": event.get("stream_type"),
                    "event_type": event.get("event_type"),
                    "ts": event.get("ts"),
                    "payload": event.get("payload"),
                    "proof": event.get("proof")
                })

                # Generate observation tier
                obs_result: ObservationResult = observation_op.f_obs(event)
                await event_manager.emit_event("obs.tier", {
                    "tier": obs_result.tier,
                    "f_obs": obs_result.f_obs,
                    "event": event,
                    "ts": time.time()
                })

            return validation_result

    except Exception as e: Exception:
        # Surface a 400 with the original exception message
        raise HTTPException(status_code=400, detail=f"Gateway ingestion failed: {e}")

@router.get("/gateway/status")
async def gateway_status() -> Dict[str, Any]:
    """Get gateway ingestion status and proof-chain state"""
    return {
        "status": "active",
        "proof_states": len(proof_states),
        "novelty_window": observation_op.novelty_window,
        "timestamp": time.time()
    }
