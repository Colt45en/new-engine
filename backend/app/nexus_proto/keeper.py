from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple
import math
import random


@dataclass
class EmergenceProof:
    emergence: bool
    ethics_alignment: float
    stability: float
    coherence: float
    notes: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "emergence": bool(self.emergence),
            "ethics_alignment": float(self.ethics_alignment),
            "stability": float(self.stability),
            "coherence": float(self.coherence),
            "notes": str(self.notes),
        }


class KeeperEngine:
    """
    Practical "keeper" gate for world creation and risky actions.

    This is intentionally *not mystical*: it's a deterministic control layer.
    """

    def __init__(self, *, seed: int = 12345):
        self.seed = int(seed)
        self.rng = random.Random(self.seed)
        self._cycle = 0

        # tunables
        self.min_ethics = 0.70
        self.min_stability = 0.65
        self.min_coherence = 0.60

        # metrics (simulated signals)
        self.ethics_alignment = 0.75
        self.stability = 0.72
        self.coherence = 0.68

    def step(self) -> Dict[str, float]:
        """
        One keeper cycle: metrics drift slightly but deterministically.
        """
        self._cycle += 1

        # tiny bounded drift (deterministic)
        def drift(v: float, amp: float) -> float:
            v += (self.rng.random() - 0.5) * amp
            return min(1.0, max(0.0, v))

        # keep stability more inert
        self.ethics_alignment = drift(self.ethics_alignment, 0.010)
        self.stability = drift(self.stability, 0.006)
        self.coherence = drift(self.coherence, 0.012)

        return {
            "cycle": float(self._cycle),
            "ethics_alignment": float(self.ethics_alignment),
            "stability": float(self.stability),
            "coherence": float(self.coherence),
        }

    def prove_emergence(self) -> EmergenceProof:
        ok = (
            self.ethics_alignment >= self.min_ethics and
            self.stability >= self.min_stability and
            self.coherence >= self.min_coherence
        )
        notes = "thresholds_met" if ok else "thresholds_not_met"
        return EmergenceProof(
            emergence=ok,
            ethics_alignment=self.ethics_alignment,
            stability=self.stability,
            coherence=self.coherence,
            notes=notes,
        )

    def authorize(self, action: str, context: Optional[Dict[str, Any]] = None) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Authorize an action; returns (allowed, reason, audit_payload).
        """
        context = context or {}
        proof = self.prove_emergence()
        allowed = proof.emergence
        reason = "allowed" if allowed else "blocked_by_keeper_thresholds"
        audit = {
            "action": action,
            "allowed": allowed,
            "reason": reason,
            "proof": proof.to_dict(),
            "context": context,
        }
        return allowed, reason, audit

    @property
    def cycle(self) -> int:
        return self._cycle
