from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


def _sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canonical_event_dict(ev: Dict[str, Any]) -> Dict[str, Any]:
    """
    Canonical form for hashing (GWP v1):
      {stream_type, event_type, ts, payload, proof:{seq, prev_hash}}
    NOTE: proof.hash is intentionally excluded from the canonical form.
    """
    proof = ev.get("proof") or {}
    return {
        "stream_type": ev.get("stream_type"),
        "event_type": ev.get("event_type"),
        "ts": ev.get("ts"),
        "payload": ev.get("payload"),
        "proof": {
            "seq": proof.get("seq"),
            "prev_hash": proof.get("prev_hash"),
        },
    }


def compute_event_hash(ev: Dict[str, Any]) -> str:
    canon = canonical_event_dict(ev)
    blob = json.dumps(canon, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return _sha256_hex(blob)


@dataclass
class ProofState:
    last_seq: int = 0
    last_hash: str = ""


def validate_event(ev: Dict[str, Any], *, max_age_s: int) -> Tuple[bool, str]:
    # basic shape
    for k in ("stream_type", "event_type", "ts", "payload", "proof"):
        if k not in ev:
            return False, f"missing field: {k}"
    proof = ev.get("proof") or {}
    for k in ("seq", "prev_hash", "hash"):
        if k not in proof:
            return False, f"missing proof field: {k}"

    # types
    try:
        _ = str(ev["stream_type"])
        _ = str(ev["event_type"])
        ts = float(ev["ts"])
        seq = int(proof["seq"])
        prev_hash = str(proof["prev_hash"] or "")
        _hash = str(proof["hash"])
    except Exception:
        return False, "bad field types"

    if seq < 1:
        return False, "proof.seq must be >= 1"

    # age
    now = time.time()
    if ts > now + 30:
        return False, "event ts is in the future"
    if max_age_s and (now - ts) > max_age_s:
        return False, "event too old"

    # hash
    expected = compute_event_hash(ev)
    if _hash != expected:
        return False, "proof.hash mismatch"

    # prev_hash must be hex or empty (first event)
    if prev_hash and any(c not in "0123456789abcdef" for c in prev_hash.lower()):
        return False, "proof.prev_hash not hex"
    return True, "ok"


def validate_chain(ev: Dict[str, Any], state: ProofState) -> Tuple[bool, str, ProofState]:
    proof = ev["proof"]
    seq = int(proof["seq"])
    prev_hash = str(proof["prev_hash"] or "")
    h = str(proof["hash"])

    # chain: prev_hash matches last_hash and seq increments by 1
    if state.last_seq == 0:
        # first event in stream
        if prev_hash not in ("", "0" * 64):
            return False, "first event prev_hash must be empty or 64 zeros", state
        if seq != 1:
            return False, "first event seq must be 1", state
    else:
        if seq != state.last_seq + 1:
            return False, f"seq gap: expected {state.last_seq + 1}, got {seq}", state
        if prev_hash != state.last_hash:
            return False, "prev_hash mismatch", state

    return True, "ok", ProofState(last_seq=seq, last_hash=h)


def normalize_gateway_payload(body: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], str]:
    """Returns (events, mode) where mode is 'batch' or 'single'."""
    if isinstance(body, dict) and "batch" in body and isinstance(body["batch"], list):
        return list(body["batch"]), "batch"
    return [body], "single"
