from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Any


class ChunkState(str, Enum):
    UNLOADED = "Unloaded"
    LOADING_META = "LoadingMeta"
    LOADING_ASSETS = "LoadingAssets"
    LOADED_WARM = "LoadedWarm"
    ACTIVE = "Active"
    COOLING_DOWN = "CoolingDown"


class WorldBiome(str, Enum):
    FOREST = "forest"
    DESERT = "desert"
    MOUNTAIN = "mountain"
    OCEAN = "ocean"
    TUNDRA = "tundra"
    SWAMP = "swamp"


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    def distance_to(self, other: "Vec3") -> float:
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return (dx*dx + dy*dy + dz*dz) ** 0.5

    def to_dict(self) -> Dict[str, float]:
        return {"x": float(self.x), "y": float(self.y), "z": float(self.z)}

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Vec3":
        return Vec3(float(d["x"]), float(d["y"]), float(d["z"]))


@dataclass(frozen=True)
class AABB:
    min: Vec3
    max: Vec3

    def contains(self, p: Vec3) -> bool:
        return (self.min.x <= p.x <= self.max.x and
                self.min.y <= p.y <= self.max.y and
                self.min.z <= p.z <= self.max.z)

    def center(self) -> Vec3:
        return Vec3(
            (self.min.x + self.max.x) / 2.0,
            (self.min.y + self.max.y) / 2.0,
            (self.min.z + self.max.z) / 2.0,
        )

    def size_xz(self) -> float:
        return float(self.max.x - self.min.x)

    def to_dict(self) -> Dict[str, Any]:
        return {"min": self.min.to_dict(), "max": self.max.to_dict()}

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "AABB":
        return AABB(Vec3.from_dict(d["min"]), Vec3.from_dict(d["max"]))


@dataclass
class ChunkMetadata:
    chunk_id: str
    biome: WorldBiome
    seed: int
    aabb: AABB
    terrain_detail: float
    story_beats: List[str]
    npc_population: int
    poi_count: int
    coherence_score: float
    magic_density: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "biome": self.biome.value,
            "seed": int(self.seed),
            "aabb": self.aabb.to_dict(),
            "terrain_detail": float(self.terrain_detail),
            "story_beats": list(self.story_beats),
            "npc_population": int(self.npc_population),
            "poi_count": int(self.poi_count),
            "coherence_score": float(self.coherence_score),
            "magic_density": float(self.magic_density),
        }


@dataclass
class SpawningConstraints:
    min_distance_between_agents: float = 5.0
    max_agents_per_chunk: int = 20
    biome_preferences: Optional[Dict[WorldBiome, float]] = None
    spawn_on_terrain_only: bool = True
    respect_poi_radius: float = 10.0


@dataclass
class ChunkRecord:
    chunk_id: str
    aabb: AABB
    state: ChunkState = ChunkState.UNLOADED
    # internal timers for simulation transitions
    state_ticks: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "aabb": self.aabb.to_dict(),
            "state": self.state.value,
            "state_ticks": int(self.state_ticks),
        }
