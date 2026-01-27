from __future__ import annotations

from dataclasses import dataclass
# Avoid typing imports to work around Python 3.13 issues
import random
from typing import Any, Dict, List, Sequence, Mapping, Literal

from .nexus_types import ChunkRecord, ChunkMetadata, WorldBiome
from .thermodynamic import ThermoState, ThermodynamicSymbolicEngine
from .streaming import StreamingManager
from .integration import StreamingAwareWorldGenerator
from .novasynapse import NovaSynapseAI


@dataclass
class WorldBundle:
    world_id: str
    world_name: str
    primary_biome: WorldBiome
    story_beats: Sequence[str]
    chunks: Sequence[Dict[str, Any]]
    metrics: Mapping[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.world_id,
            "name": self.world_name,
            "biome": self.primary_biome.value,
            "story_beats": list(self.story_beats),
            "chunks": len(self.chunks),
            "chunk_meta": list(self.chunks),
            "metrics": dict(self.metrics),
        }


class AdvancedWorldPipeline:
    """Builds 9 interconnected chunks (3x3) with consistent theming."""

    def __init__(self, *, seed: int, streaming: StreamingManager, integrator: StreamingAwareWorldGenerator) -> None:
        self.seed = int(seed)
        self.streaming: StreamingManager = streaming
        self.integrator: StreamingAwareWorldGenerator = integrator
        self.ai = NovaSynapseAI(seed=seed)
        self.thermo = ThermodynamicSymbolicEngine()

    def build_world_chunks(self, *, world_id: str, world_name: str, center_chunk: str = "C_0_0") -> "WorldBundle":
        rng = random.Random((hash(world_id) ^ (self.seed * 0x85EBCA6B)) & 0x7fffffff)
        cx, cz = self._parse_chunk(center_chunk)
        coords: list[tuple[int, int]] = [(cx + dx, cz + dz) for dz in (-1, 0, 1) for dx in (-1, 0, 1)]

        center_rec: ChunkRecord = self.streaming.ensure_chunk(cx, cz)
        primary: WorldBiome = self.ai.select_biome(center_chunk, center_rec.aabb, magic_density_hint=0.6)

        transitions: dict[WorldBiome, list[WorldBiome]] = {
            WorldBiome.FOREST: [WorldBiome.FOREST, WorldBiome.SWAMP, WorldBiome.MOUNTAIN],
            WorldBiome.SWAMP: [WorldBiome.SWAMP, WorldBiome.FOREST, WorldBiome.OCEAN],
            WorldBiome.MOUNTAIN: [WorldBiome.MOUNTAIN, WorldBiome.FOREST, WorldBiome.TUNDRA],
            WorldBiome.TUNDRA: [WorldBiome.TUNDRA, WorldBiome.MOUNTAIN, WorldBiome.DESERT],
            WorldBiome.DESERT: [WorldBiome.DESERT, WorldBiome.MOUNTAIN, WorldBiome.OCEAN],
            WorldBiome.OCEAN: [WorldBiome.OCEAN, WorldBiome.SWAMP, WorldBiome.DESERT],
        }

        theme_beats: List[str] = self._theme_story(primary, rng)

        chunks: List[Dict[str, Any]] = []
        total_poi = 0
        total_npcs = 0
        coherence_sum = 0.0
        entropy_sum = 0.0
        free_energy_sum = 0.0
        regimes: Dict[str, int] = {}

        for (x, z) in coords:
            rec: ChunkRecord = self.streaming.ensure_chunk(x, z)
            cid: str = rec.chunk_id

            dist: int = abs(x - cx) + abs(z - cz)
            pool: List[WorldBiome] = transitions[primary]
            biome: WorldBiome = primary if dist == 0 else (primary if rng.random() < max(0.15, 0.65 - 0.2 * dist) else rng.choice(pool))

            meta: ChunkMetadata = self.integrator.generate_chunk(cid, rec.aabb)
            meta.biome = biome
            meta.story_beats = list(dict.fromkeys(theme_beats + meta.story_beats))[:4]

            thermo: ThermoState = self.thermo.analyze(
                coherence_score=meta.coherence_score,
                magic_density=meta.magic_density,
                npc_population=meta.npc_population,
                poi_count=meta.poi_count,
            )

            md: Dict[str, Any] = meta.to_dict()
            md["thermodynamic"] = thermo.to_dict()
            chunks.append(md)

            total_poi += meta.poi_count
            total_npcs += meta.npc_population
            coherence_sum += meta.coherence_score
            entropy_sum += thermo.entropy
            free_energy_sum += thermo.free_energy
            regimes[thermo.regime] = regimes.get(thermo.regime, 0) + 1

        n: int = max(1, len(chunks))
        thermodynamic_state: str = max(regimes.items(), key=lambda kv: kv[1])[0] if regimes else "equilibrium"
        regime_histogram: Dict[str, int] = regimes

        metrics: Dict[str, Any] = {
            "total_poi": total_poi,
            "total_npcs": total_npcs,
            "avg_coherence": coherence_sum / n,
            "avg_entropy": entropy_sum / n,
            "avg_free_energy": free_energy_sum / n,
            "thermodynamic_state": thermodynamic_state,
            "regime_histogram": regime_histogram,
        }

        return WorldBundle(world_id, world_name, primary, theme_beats[:2], chunks, metrics)

    def _parse_chunk(self, chunk_id: str) -> tuple[int, int] | tuple[Literal[0], Literal[0]]:
        try:
            _, xs, zs = chunk_id.split("_")
            return int(xs), int(zs)
        except Exception:
            return 0, 0

    def _theme_story(self, biome: WorldBiome, rng: random.Random) -> List[str]:
        library: Dict[WorldBiome, List[str]] = {
            WorldBiome.FOREST: [
                "Ancient trees whisper secrets of forgotten civilizations",
                "Hidden groves contain portals to other realms",
                "A covenant of moss and moonlight binds the paths",
            ],
            WorldBiome.DESERT: [
                "Glass dunes sing when the sun strikes at noon",
                "Buried temples trade memory for water",
                "Mirage caravans map routes that shouldn't exist",
            ],
            WorldBiome.MOUNTAIN: [
                "Sky mines echo with voices from deeper strata",
                "A shattered pass hides a shrine of gravity",
                "Thunder-scripts carve themselves into stone",
            ],
            WorldBiome.OCEAN: [
                "Black currents carry relics of drowned dynasties",
                "Reef-temples bloom with bioluminescent law",
                "Storm fronts arrive like living borders",
            ],
            WorldBiome.TUNDRA: [
                "Aurora rifts stitch the horizon into new shapes",
                "Ice cairns preserve vows that still enforce themselves",
                "White outposts barter warmth for truth",
            ],
            WorldBiome.SWAMP: [
                "Lantern-mires guide travelers into bargains",
                "Witch pools reflect futures that cost a memory",
                "Bone bridges rearrange to deny pursuit",
            ],
        }
        beats: List[str] = list(library[biome])
        rng.shuffle(beats)
        return beats[:2]
