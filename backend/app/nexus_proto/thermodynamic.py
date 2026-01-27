from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict
import math


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


@dataclass(frozen=True)
class ThermoState:
    entropy: float
    free_energy: float
    coherence: float
    regime: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entropy": float(self.entropy),
            "free_energy": float(self.free_energy),
            "coherence": float(self.coherence),
            "regime": str(self.regime),
        }


class ThermodynamicSymbolicEngine:
    """Symbolic thermo model for world coherence analysis."""

    def analyze(self, *, coherence_score: float, magic_density: float, npc_population: int, poi_count: int) -> ThermoState:
        c = float(coherence_score)
        m = float(magic_density)
        n: int = max(0, int(npc_population))
        p: int = max(0, int(poi_count))

        interaction: float = 1.0 - math.exp(-n / 20.0)
        anchor: float = 1.0 - math.exp(-p / 10.0)

        entropy: float = clamp01(0.55 * interaction + 0.35 * m - 0.25 * anchor + 0.10 * (1.0 - c))
        coherence: float = clamp01(0.65 * c + 0.25 * anchor - 0.15 * entropy)
        free_energy: float = clamp01(0.60 * m + 0.25 * interaction - 0.15 * coherence)

        regime: str = self._regime(entropy=entropy, free_energy=free_energy, coherence=coherence)
        return ThermoState(entropy=entropy, free_energy=free_energy, coherence=coherence, regime=regime)

    def _regime(self, *, entropy: float, free_energy: float, coherence: float) -> str:
        if coherence > 0.75 and entropy < 0.35:
            return "equilibrium"
        if free_energy > 0.72 and entropy > 0.55:
            return "chaotic"
        if coherence < 0.35 and entropy < 0.40:
            return "frozen"
        return "dissipative"
