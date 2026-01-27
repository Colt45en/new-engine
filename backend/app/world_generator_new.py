from __future__ import annotations

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import random
import math


# ============================================================================
# Core Types
# ============================================================================

class WorldBiome(Enum):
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


@dataclass(frozen=True)
class AABB:
    min: Vec3
    max: Vec3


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


# ============================================================================
# Thermodynamic Symbolic Engine
# ============================================================================

class SystemState(Enum):
    EQUILIBRIUM = "equilibrium"
    NEGENTROPIC = "negentropic"
    ENTROPIC = "entropic"
    CRITICAL = "critical"
    TRANSITION = "transition"


@dataclass
class Microstate:
    symbolic_pattern: str
    energy_level: float
    probability: float
    connections: set[str]
    semantic_density: float


class ThermodynamicSymbolicEngine:
    """Symbolic thermodynamic modeling for world coherence"""

    def __init__(self) -> None:
        self.microstates: Dict[str, Microstate] = {}
        self.system_entropy: float = 0.0
        self.equilibrium_threshold: float = 0.1
        self.negentropy_buffer: float = 0.0

    def add_microstate(self, pattern: str, energy: float, semantic_density: float) -> None:
        # Insert/update microstate
        self.microstates[pattern] = Microstate(
            symbolic_pattern=pattern,
            energy_level=float(energy),
            probability=0.0,  # will be normalized below
            connections=set(),
            semantic_density=float(semantic_density),
        )
        self._normalize_probabilities()
        self._update_system_entropy()

    def _normalize_probabilities(self) -> None:
        """Normalize microstate probabilities to sum to 1.0 (energy-weighted)."""
        if not self.microstates:
            return

        total_energy: float | int = sum(m.energy_level for m: Microstate in self.microstates.values())

        if total_energy <= 0.0:
            # uniform fallback
            p: float = 1.0 / len(self.microstates)
            for k, m in self.microstates.items():
                self.microstates[k] = Microstate(
                    symbolic_pattern=m.symbolic_pattern,
                    energy_level=m.energy_level,
                    probability=p,
                    connections=m.connections,
                    semantic_density=m.semantic_density,
                )
            return

        for k, m in self.microstates.items():
            p: float = m.energy_level / total_energy
            self.microstates[k] = Microstate(
                symbolic_pattern=m.symbolic_pattern,
                energy_level=m.energy_level,
                probability=float(p),
                connections=m.connections,
                semantic_density=m.semantic_density,
            )

    def _update_system_entropy(self) -> None:
        if not self.microstates:
            self.system_entropy = 0.0
            return

        probs: List[float] = [m.probability for m: Microstate in self.microstates.values()]
        # compute entropy while guarding against log(0)
        self.system_entropy = -sum(p * math.log(p + 1e-10) for p: float in probs)

    def detect_entropy_shift(self, input_pattern: str) -> SystemState:
        pattern_complexity: float = self._calculate_pattern_complexity(input_pattern)
        current_entropy: float = self.system_entropy

        if abs(pattern_complexity - current_entropy) < self.equilibrium_threshold:
            return SystemState.EQUILIBRIUM

        if pattern_complexity < current_entropy:
            self.negentropy_buffer += (current_entropy - pattern_complexity)
            return SystemState.NEGENTROPIC

        return SystemState.ENTROPIC

    def _calculate_pattern_complexity(self, pattern: str) -> float:
        if not pattern:
            return 0.0

        unique_symbols: int = len(set(pattern))
        total_symbols: int = len(pattern)
        if total_symbols <= 0:
            return 0.0

        compression_ratio: float = unique_symbols / total_symbols
        return -math.log(compression_ratio + 1e-10)


# ============================================================================
# NovaSynapse AI
# ============================================================================

class Omega:
    """Ω-Time Weaver - bounded drift prediction."""

    def __init__(self) -> None:
        self.predictions: List[float] = []

    def predict_future(self, history: List[float]) -> float:
        history = list(history or [])
        if not history:
            return 0.5

        if len(history) < 4:
            return float(history[-1])

        # Simple linear prediction for stability
        if len(history) >= 2:
            nxt: float = history[-1] + (history[-1] - history[-2]) * 0.1
            return max(0.0, min(1.0, float(nxt)))

        return float(history[-1])


class NovaSynapse:
    """Advanced self-evolving AI for world generation"""

    def __init__(self, instance_id: str) -> None:
        self.instance_id: str = instance_id
        self.compression_ratios: List[float] = []
        self.memory: Dict[str, Any] = {}
        self.omega = Omega()

    def evolve_intelligence(self, rng: random.Random) -> None:
        """Evolve through compression and prediction (deterministic via provided RNG)."""
        if not self.compression_ratios:
            self.compression_ratios.append(0.5)
            return

        history: List[float] = self.compression_ratios[-10:]
        next_ratio: float = self.omega.predict_future(history)
        next_ratio: float = max(0.0, min(1.0, next_ratio + rng.normalvariate(0.0, 0.01)))
        self.compression_ratios.append(float(next_ratio))

    def generate_biome(self, location: Vec3, seed: int) -> WorldBiome:
        """AI-powered biome generation (deterministic)."""

        evolution_factor: float = self.compression_ratios[-1] if self.compression_ratios else 0.5
        height = float(location.y)
        noise = float((location.x * 0.01 + location.z * 0.02) % 1.0)

        if height > 100:
            return WorldBiome.MOUNTAIN
        if height < -10:
            return WorldBiome.OCEAN
        if noise < 0.2 + evolution_factor * 0.1:
            return WorldBiome.DESERT
        if noise < 0.5 + evolution_factor * 0.1:
            return WorldBiome.FOREST
        if noise < 0.7 + evolution_factor * 0.1:
            return WorldBiome.SWAMP
        return WorldBiome.TUNDRA

    def generate_story_beats(self, biome: WorldBiome, seed: int) -> List[str]:
        """Generate narrative elements for the world (deterministic)."""
        rng = random.Random(seed)

        story_templates: Dict[WorldBiome, List[str]] = {
            WorldBiome.FOREST: [
                "Ancient trees whisper secrets of forgotten civilizations",
                "Hidden groves contain portals to other realms",
                "Forest spirits guide lost travelers",
            ],
            WorldBiome.DESERT: [
                "Sandstorms reveal buried treasures and ancient ruins",
                "Oasis towns harbor mysterious merchants",
                "Desert winds carry echoes of long-lost prophecies",
            ],
            WorldBiome.MOUNTAIN: [
                "Mountain peaks touch the clouds, home to sky spirits",
                "Deep caverns hold crystals of immense power",
                "Avalanches reveal paths to hidden valleys",
            ],
            WorldBiome.OCEAN: [
                "Stormy seas hide underwater kingdoms",
                "Islands appear and disappear with the tides",
                "Sea creatures guard ancient shipwrecks",
            ],
            WorldBiome.TUNDRA: [
                "Endless snow fields conceal nomadic tribes",
                "Aurora lights reveal glimpses of other worlds",
                "Frozen lakes hold memories of warmer times",
            ],
            WorldBiome.SWAMP: [
                "Misty marshes hide alchemical secrets",
                "Will-o'-wisps lead to forgotten treasures",
                "Swamp creatures guard ancient rituals",
            ],
        }

        templates: List[str] = story_templates.get(biome, ["A mysterious place with untold stories"])
        return rng.sample(templates, min(3, len(templates)))


# ============================================================================
# Integrated World Generator
# ============================================================================

class AdvancedWorldGenerator:
    """
    Seamless integration of AI systems for world generation
    Combines thermodynamic analysis, AI evolution, and streaming awareness
    """

    def __init__(self) -> None:
        self.thermodynamic_engine = ThermodynamicSymbolicEngine()
        self.nova_ai = NovaSynapse("world_generator_ai")
        self.generated_worlds: Dict[str, Dict[str, Any]] = {}

    def generate_world(self, world_id: str, name: str, seed: Optional[int] = None) -> Dict[str, Any]:
        # Seed: allow 0, only default when None — narrow Optional to a local int for the typechecker
        seed_int: int = seed if seed is not None else random.randint(0, 2**31 - 1)

        rng = random.Random(seed_int)

        # Evolve AI deterministically for this generation
        self.nova_ai.evolve_intelligence(rng)

        center = Vec3(0.0, 0.0, 0.0)
        biome: WorldBiome = self.nova_ai.generate_biome(center, seed_int)
        story_beats: List[str] = self.nova_ai.generate_story_beats(biome, seed_int)

        # Thermodynamic properties
        world_pattern: str = f"{name}_{biome.value}_{seed}"
        self.thermodynamic_engine.add_microstate(world_pattern, 100.0, 0.8)
        entropy_state: SystemState = self.thermodynamic_engine.detect_entropy_shift(world_pattern)

        chunks: List[ChunkMetadata] = self._generate_chunks(world_id, seed_int, story_beats)

        total_poi: int = sum(c.poi_count for c: ChunkMetadata in chunks)
        total_npcs: int = sum(c.npc_population for c: ChunkMetadata in chunks)
        avg_coherence: float = (sum(c.coherence_score for c: ChunkMetadata in chunks) / len(chunks)) if chunks else 0.5
        avg_magic: float = (sum(c.magic_density for c: ChunkMetadata in chunks) / len(chunks)) if chunks else 0.3

        world_data: Dict[str, Any] = {
            "id": world_id,
            "name": name,
            "seed": seed_int,
            "biome": biome.value,
            "story_beats": story_beats,
            "chunks": [self._chunk_to_dict(c) for c: ChunkMetadata in chunks],
            "metrics": {
                "total_chunks": len(chunks),
                "total_poi": total_poi,
                "total_npcs": total_npcs,
                "avg_coherence": avg_coherence,
                "avg_magic_density": avg_magic,
                "thermodynamic_state": entropy_state.value,
                "system_entropy": self.thermodynamic_engine.system_entropy,
            },
            "ai_evolution": {
                "compression_ratio": self.nova_ai.compression_ratios[-1] if self.nova_ai.compression_ratios else 0.5,
                "memory_size": len(self.nova_ai.memory),
            },
        }

        self.generated_worlds[world_id] = world_data
        return world_data

    def _generate_chunks(self, world_id: str, seed: int, story_beats: List[str]) -> List[ChunkMetadata]:
        chunks: List[ChunkMetadata] = []

        for x: int in range(-1, 2):
            for z: int in range(-1, 2):
                chunk_id: str = f"{world_id}_chunk_{x}_{z}"
                chunk_seed: int = seed + x * 1000 + z * 100
                rng = random.Random(chunk_seed)

                aabb = AABB(
                    min=Vec3(x * 100, -50, z * 100),
                    max=Vec3((x + 1) * 100, 150, (z + 1) * 100),
                )

                center = Vec3((x + 0.5) * 100, 0, (z + 0.5) * 100)
                chunk_biome: WorldBiome = self.nova_ai.generate_biome(center, chunk_seed)

                terrain_detail: float = rng.uniform(0.3, 0.9)
                poi_count = int(terrain_detail * 10)
                npc_population = int(terrain_detail * 20)
                coherence: float = rng.uniform(0.4, 0.9)
                magic_density: float = rng.uniform(0.1, 0.8)

                chunks.append(
                    ChunkMetadata(
                        chunk_id=chunk_id,
                        biome=chunk_biome,
                        seed=int(chunk_seed),
                        aabb=aabb,
                        terrain_detail=terrain_detail,
                        story_beats=story_beats[:2],
                        npc_population=npc_population,
                        poi_count=poi_count,
                        coherence_score=coherence,
                        magic_density=magic_density,
                    )
                )

        return chunks

    def _chunk_to_dict(self, chunk: ChunkMetadata) -> Dict[str, Any]:
        return {
            "id": chunk.chunk_id,
            "biome": chunk.biome.value,
            "seed": chunk.seed,
            "bounds": {
                "min": {"x": chunk.aabb.min.x, "y": chunk.aabb.min.y, "z": chunk.aabb.min.z},
                "max": {"x": chunk.aabb.max.x, "y": chunk.aabb.max.y, "z": chunk.aabb.max.z},
            },
            "terrain_detail": chunk.terrain_detail,
            "story_beats": chunk.story_beats,
            "npc_population": chunk.npc_population,
            "poi_count": chunk.poi_count,
            "coherence_score": chunk.coherence_score,
            "magic_density": chunk.magic_density,
        }

    def get_world(self, world_id: str) -> Optional[Dict[str, Any]]:
        return self.generated_worlds.get(world_id)


# Global world generator instance
world_generator = AdvancedWorldGenerator()

if __name__ == "__main__":
    w: Dict[str, Any] = world_generator.generate_world("world_001", "NexusPrime", seed=12345)
    # use a single formatted string so print receives a str and `w` is guaranteed bound
    print(f'Generated: {w["name"]} | biome: {w["biome"]} | chunks: {w["metrics"]["total_chunks"]}')