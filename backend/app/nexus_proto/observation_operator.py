from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


def _hash_event(ev: Dict[str, Any]) -> str:
    blob = json.dumps(ev, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


@dataclass
class ObservationResult:
    tier: int
    f_obs: Dict[str, float]
    suggested_action: Optional[str] = None
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"tier": self.tier, "f_obs": dict(self.f_obs)}
        if self.suggested_action:
            out["suggested_action"] = self.suggested_action
        if self.notes:
            out["notes"] = list(self.notes)
        return out


class ObservationOperator:
    """
    Deterministic F_obs prototype.

    Inputs (recommended by spec):
      obs_out = f_obs(event, urc_snapshot, lex_snapshot, memory_state)

    In this prototype:
      - urc_snapshot: runtime status subset (keeper/policy/gates)
      - lex_snapshot: (optional) caller-provided
      - memory_state: recent event digests (tail)
    """

    def __init__(self, *, novelty_window: int = 256):
        self.novelty_window = max(16, int(novelty_window))
        self._recent_hashes: List[str] = []

    def _remember(self, h: str) -> None:
        self._recent_hashes.append(h)
        if len(self._recent_hashes) > self.novelty_window:
            self._recent_hashes = self._recent_hashes[-self.novelty_window :]

    def f_obs(
        self,
        event: Dict[str, Any],
        *,
        urc_snapshot: Optional[Dict[str, Any]] = None,
        lex_snapshot: Optional[Dict[str, Any]] = None,
        memory_state: Optional[List[Dict[str, Any]]] = None,
    ) -> ObservationResult:
        urc_snapshot = urc_snapshot or {}
        et = str(event.get("event_type") or event.get("type") or "unknown")

        # --- salience (how important is this event?) ---
        salience = 0.4
        if et.startswith("physics."):
            salience = 0.85
        elif et.startswith("world."):
            salience = 0.75
        elif et.startswith("keeper.") or et.startswith("policy."):
            salience = 0.7
        elif et.startswith("error") or et.endswith(".error"):
            salience = 0.9

        # --- novelty (is this new relative to short-term memory?) ---
        h = _hash_event(event)
        seen = h in self._recent_hashes
        novelty = 0.15 if seen else 0.9
        self._remember(h)

        # --- self_consistency (does this cohere with current governance state?) ---
        # Prototype: if keeper is locked down, destructive-ish events lower consistency
        keeper_state = str(urc_snapshot.get("keeper_state") or "")
        destructive = et.startswith("world.delete") or et.startswith("archive.delete") or et.startswith("fs.rm")
        self_consistency = 0.92
        notes: List[str] = []
        if destructive and keeper_state and keeper_state != "OVERRIDE":
            self_consistency = 0.3
            notes.append("destructive_event_under_non_override_keeper")

        # Tiering: higher tier if high salience OR low consistency
        if self_consistency < 0.5:
            tier = 3
        elif salience > 0.8 or novelty > 0.8:
            tier = 2
        else:
            tier = 1

        suggested_action: Optional[str] = None
        # Optional nudge: if we see repeated high-salience events with low novelty, recommend "stabilize"
        if salience > 0.8 and novelty < 0.3:
            suggested_action = "stabilize"

        return ObservationResult(
            tier=tier,
            f_obs={
                "salience": float(max(0.0, min(1.0, salience))),
                "self_consistency": float(max(0.0, min(1.0, self_consistency))),
                "novelty": float(max(0.0, min(1.0, novelty))),
            },
            suggested_action=suggested_action,
            notes=notes,
        )
