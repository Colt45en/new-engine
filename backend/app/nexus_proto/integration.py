from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional
import random

from .nexus_types import ChunkRecord

from .nexus_types import (
    Vec3, AABB, ChunkState, WorldBiome,
    ChunkMetadata, SpawningConstraints
)
from .streaming import StreamingManager
from .agents import AgentFactory


class WorldBuilderStub:
    """
    Simple world builder used by the streaming integration layer.
    Replace with your richer agents later.
    """
    def __init__(self, *, seed: int = 12345) -> None:
        self.seed = int(seed)
        self.rng = random.Random(self.seed)

    def generate_terrain(self, chunk_id: str, biome: WorldBiome, aabb: AABB) -> float:
        # deterministic "terrain detail" based on biome + chunk_id
        base: float = {
            WorldBiome.FOREST: 0.65,
            WorldBiome.DESERT: 0.35,
            WorldBiome.MOUNTAIN: 0.80,
            WorldBiome.OCEAN: 0.25,
            WorldBiome.TUNDRA: 0.30,
            WorldBiome.SWAMP: 0.55,
        }.get(biome, 0.5)
        jitter: float = (hash(chunk_id) % 100) / 1000.0
        return min(1.0, max(0.05, base + jitter))

    def generate_narrative(self, chunk_id: str, biome: WorldBiome) -> List[str]:
        beats_by: Dict[WorldBiome, List[str]] = {
            WorldBiome.FOREST: ["whispering_grove", "lost_path", "moon_altar"],
            WorldBiome.DESERT: ["glass_dunes", "sunken_ruin", "mirage_market"],
            WorldBiome.MOUNTAIN: ["broken_pass", "sky_mine", "echo_shrine"],
            WorldBiome.OCEAN: ["reef_temple", "storm_front", "black_current"],
            WorldBiome.TUNDRA: ["white_outpost", "ice_cairn", "aurora_rift"],
            WorldBiome.SWAMP: ["lantern_mire", "bone_bridge", "witch_pool"],
        }
        beats: List[str] = beats_by.get(biome, ["strange_sign", "quiet_hum"])
        # choose 2-3 deterministically
        n: int = 2 + (hash(chunk_id + biome.value) % 2)
        return beats[:n]


class StreamingAwareWorldGenerator:
    def __init__(self, streaming_manager: StreamingManager, world_builder: WorldBuilderStub, agent_factory: AgentFactory, *, seed: int = 12345) -> None:
        self.streaming: StreamingManager = streaming_manager
        self.world_builder: WorldBuilderStub = world_builder
        self.agent_factory: AgentFactory = agent_factory
        self.seed = int(seed)
        self.rng = random.Random(self.seed)

        self.generated_chunks: Dict[str, ChunkMetadata] = {}
        self.spawned_agents: Dict[str, List[str]] = {}

    def generate_chunk(self, chunk_id: str, aabb: AABB, seed: Optional[int] = None) -> ChunkMetadata:
        if chunk_id in self.generated_chunks:
            return self.generated_chunks[chunk_id]

        seed = int(seed if seed is not None else (hash(chunk_id) & 0x7fffffff))
        rng = random.Random(seed)

        biome: WorldBiome = self._select_biome(aabb, rng=rng)
        terrain_detail: float = self.world_builder.generate_terrain(chunk_id, biome, aabb)
        story_beats: List[str] = self.world_builder.generate_narrative(chunk_id, biome)

        poi_count: int = self._estimate_poi_count(biome, aabb)
        npc_population: int = self._estimate_npc_population(biome, terrain_detail)
        coherence: float = self._calculate_coherence(biome, terrain_detail, story_beats)
        magic_density: float = self._estimate_magic_density(biome)

        meta = ChunkMetadata(
            chunk_id=chunk_id,
            biome=biome,
            seed=seed,
            aabb=aabb,
            terrain_detail=terrain_detail,
            story_beats=story_beats,
            npc_population=npc_population,
            poi_count=poi_count,
            coherence_score=coherence,
            magic_density=magic_density,
        )
        self.generated_chunks[chunk_id] = meta
        return meta

    def spawn_agents_in_chunk(self, chunk_id: str, constraints: Optional[SpawningConstraints] = None) -> List[str]:
        chunk: ChunkRecord | None = self.streaming.get_chunk(chunk_id)
        if not chunk or chunk.state != ChunkState.ACTIVE:
            return []

        meta: ChunkMetadata = self.generated_chunks.get(chunk_id) or self.generate_chunk(chunk_id, chunk.aabb)

        constraints = constraints or SpawningConstraints()
        count: int = min(meta.npc_population, constraints.max_agents_per_chunk)

        spawn_points: List[Vec3] = self._calculate_spawn_points(meta, count=count, constraints=constraints)

        spawned_ids: List[str] = []
        for p in spawn_points:
            aid: str = self.agent_factory.spawn_agent(
                position=p,
                biome=meta.biome,
                chunk_id=chunk_id,
                story_context=meta.story_beats,
                magic_affinity=meta.magic_density,
            )
            spawned_ids.append(aid)

        self.spawned_agents[chunk_id] = spawned_ids
        return spawned_ids

    def cleanup_chunk(self, chunk_id: str) -> None:
        for aid in self.spawned_agents.get(chunk_id, []):
            self.agent_factory.despawn_agent(aid)
        self.spawned_agents.pop(chunk_id, None)
        self.generated_chunks.pop(chunk_id, None)

    # ---------------- private ----------------

    def _select_biome(self, aabb: AABB, *, rng: random.Random) -> WorldBiome:
        c: Vec3 = aabb.center()
        height: float = c.y
        noise_val: float = (c.x * 0.01 + c.z * 0.02) % 1.0
        if height > 100:
            return WorldBiome.MOUNTAIN
        if height < -10:
            return WorldBiome.OCEAN
        if noise_val < 0.2:
            return WorldBiome.DESERT
        if noise_val < 0.5:
            return WorldBiome.FOREST
        if noise_val < 0.7:
            return WorldBiome.SWAMP
        return WorldBiome.TUNDRA

    def _estimate_poi_count(self, biome: WorldBiome, aabb: AABB) -> int:
        size: float = aabb.size_xz()
        base = int(size / 50)
        mult: float = {
            WorldBiome.FOREST: 1.5,
            WorldBiome.DESERT: 0.5,
            WorldBiome.MOUNTAIN: 1.2,
            WorldBiome.OCEAN: 0.3,
            WorldBiome.TUNDRA: 0.4,
            WorldBiome.SWAMP: 0.8,
        }.get(biome, 1.0)
        return max(1, int(base * mult))

    def _estimate_npc_population(self, biome: WorldBiome, terrain_detail: float) -> int:
        base = int(terrain_detail * 20)
        mult: float = {
            WorldBiome.FOREST: 1.3,
            WorldBiome.DESERT: 0.6,
            WorldBiome.MOUNTAIN: 0.8,
            WorldBiome.OCEAN: 0.2,
            WorldBiome.TUNDRA: 0.5,
            WorldBiome.SWAMP: 0.7,
        }.get(biome, 1.0)
        return max(1, int(base * mult))

    def _calculate_coherence(self, biome: WorldBiome, terrain_detail: float, story_beats: List[str]) -> float:
        coherence = float(terrain_detail)
        coherence += len(story_beats) * 0.05
        if biome in (WorldBiome.FOREST, WorldBiome.MOUNTAIN):
            coherence += 0.1
        return min(1.0, max(0.0, coherence))

    def _estimate_magic_density(self, biome: WorldBiome) -> float:
        return {
            WorldBiome.FOREST: 0.6,
            WorldBiome.DESERT: 0.3,
            WorldBiome.MOUNTAIN: 0.8,
            WorldBiome.OCEAN: 0.4,
            WorldBiome.TUNDRA: 0.2,
            WorldBiome.SWAMP: 0.9,
        }.get(biome, 0.5)

    def _estimate_poi_locations(self, meta: ChunkMetadata) -> List[Vec3]:
        rng = random.Random(meta.seed)
        pois: List[Vec3] = []
        for _ in range(meta.poi_count):
            x: float = rng.uniform(meta.aabb.min.x, meta.aabb.max.x)
            y: float = rng.uniform(meta.aabb.min.y, meta.aabb.max.y)
            z: float = rng.uniform(meta.aabb.min.z, meta.aabb.max.z)
            pois.append(Vec3(x, y, z))
        return pois

    def _is_poi_safe(self, p: Vec3, meta: ChunkMetadata, constraints: SpawningConstraints) -> bool:
        for poi in self._estimate_poi_locations(meta):
            if p.distance_to(poi) < constraints.respect_poi_radius:
                return False
        return True

    def _calculate_spawn_points(self, meta: ChunkMetadata, *, count: int, constraints: SpawningConstraints) -> List[Vec3]:
        points: List[Vec3] = []
        max_attempts: int = count * 7
        rng = random.Random(meta.seed ^ 0xA5A5A5A5)
        attempts = 0

        while len(points) < count and attempts < max_attempts:
            x: float = rng.uniform(meta.aabb.min.x, meta.aabb.max.x)
            y: float = rng.uniform(meta.aabb.min.y, meta.aabb.max.y)
            z: float = rng.uniform(meta.aabb.min.z, meta.aabb.max.z)
            cand = Vec3(x, y, z)

            ok = True
            for ex in points:
                if ex.distance_to(cand) < constraints.min_distance_between_agents:
                    ok = False
                    break
            if ok and not self._is_poi_safe(cand, meta, constraints):
                ok = False

            if ok:
                points.append(cand)

            attempts += 1

        return points
