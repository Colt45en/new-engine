from __future__ import annotations

from dataclasses import dataclass
from typing import Dict
import random

from .nexus_types import Vec3

from .nexus_types import WorldBiome, AABB


@dataclass(frozen=True)
class EvoConfig:
    population: int = 24
    generations: int = 10
    mutation_rate: float = 0.15


@dataclass(frozen=True)
class BiomeGenome:
    biome: WorldBiome
    w_height: float
    w_noise: float
    w_lat: float
    w_magic: float

    def clamp(self) -> "BiomeGenome":
        def c(x: float) -> float:
            return max(-3.0, min(3.0, float(x)))
        return BiomeGenome(self.biome, c(self.w_height), c(self.w_noise), c(self.w_lat), c(self.w_magic))


class NovaSynapseAI:
    """Deterministic evolutionary biome selector."""

    def __init__(self, *, seed: int = 12345, config: EvoConfig | None = None) -> None:
        self.seed = int(seed)
        self.cfg: EvoConfig = config or EvoConfig()

    def select_biome(self, chunk_id: str, aabb: AABB, *, magic_density_hint: float = 0.5) -> WorldBiome:
        rng = random.Random(self._mix_seed(chunk_id))
        f: Dict[str, float] = self._features(aabb, magic_density_hint)

        pop: list[BiomeGenome] = [self._random_genome(rng).clamp() for _ in range(self.cfg.population)]
        for _ in range(self.cfg.generations):
            scored: list[tuple[float, BiomeGenome]] = sorted(((self._fitness(g, f), g) for g in pop), key=lambda x: x[0], reverse=True)
            elites: list[BiomeGenome] = [g for _, g in scored[: max(2, len(scored)//3)]]
            new_pop: list[BiomeGenome] = list(elites)
            while len(new_pop) < self.cfg.population:
                a: BiomeGenome = rng.choice(elites)
                b: BiomeGenome = rng.choice(elites)
                child: BiomeGenome = self._crossover(a, b, rng)
                child: BiomeGenome = self._mutate(child, rng).clamp()
                new_pop.append(child)
            pop: list[BiomeGenome] = new_pop

        best: BiomeGenome = max(pop, key=lambda g: self._fitness(g, f))
        return best.biome

    def _mix_seed(self, chunk_id: str) -> int:
        return (hash(chunk_id) ^ (self.seed * 0x9E3779B1)) & 0x7fffffff

    def _features(self, aabb: AABB, magic: float) -> Dict[str, float]:
        c: Vec3 = aabb.center()
        lat: float = (c.z * 0.001) % 1.0
        noise: float = (c.x * 0.003 + c.z * 0.002) % 1.0
        height: float = (c.y + 50.0) / 200.0
        return {"height": float(height), "noise": float(noise), "lat": float(lat), "magic": float(magic)}

    def _random_genome(self, rng: random.Random) -> BiomeGenome:
        biome: WorldBiome = rng.choice(list(WorldBiome))
        return BiomeGenome(biome, rng.uniform(-2, 2), rng.uniform(-2, 2), rng.uniform(-2, 2), rng.uniform(-2, 2))

    def _fitness(self, g: BiomeGenome, f: Dict[str, float]) -> float:
        targets: Dict[str, float] = {
            WorldBiome.MOUNTAIN: {"height": 0.8, "noise": 0.6, "lat": 0.5, "magic": 0.7},
            WorldBiome.OCEAN: {"height": 0.1, "noise": 0.4, "lat": 0.5, "magic": 0.4},
            WorldBiome.DESERT: {"height": 0.4, "noise": 0.2, "lat": 0.5, "magic": 0.3},
            WorldBiome.FOREST: {"height": 0.5, "noise": 0.5, "lat": 0.5, "magic": 0.6},
            WorldBiome.SWAMP: {"height": 0.4, "noise": 0.6, "lat": 0.6, "magic": 0.9},
            WorldBiome.TUNDRA: {"height": 0.6, "noise": 0.3, "lat": 0.9, "magic": 0.2},
        }[g.biome]
        err = 0.0
        for k in ("height", "noise", "lat", "magic"):
            w: float = {"height": g.w_height, "noise": g.w_noise, "lat": g.w_lat, "magic": g.w_magic}[k]
            err += abs(w) * (f[k] - targets[k]) ** 2
        reg: float = 0.02 * (g.w_height**2 + g.w_noise**2 + g.w_lat**2 + g.w_magic**2)
        return 1.0 / (1e-6 + err + reg)

    def _crossover(self, a: BiomeGenome, b: BiomeGenome, rng: random.Random) -> BiomeGenome:
        biome: WorldBiome = a.biome if rng.random() < 0.5 else b.biome
        return BiomeGenome(
            biome,
            a.w_height if rng.random() < 0.5 else b.w_height,
            a.w_noise if rng.random() < 0.5 else b.w_noise,
            a.w_lat if rng.random() < 0.5 else b.w_lat,
            a.w_magic if rng.random() < 0.5 else b.w_magic,
        )

    def _mutate(self, g: BiomeGenome, rng: random.Random) -> BiomeGenome:
        if rng.random() < self.cfg.mutation_rate:
            g = BiomeGenome(rng.choice(list(WorldBiome)), g.w_height, g.w_noise, g.w_lat, g.w_magic)
        def m(x: float) -> float:
            return x + rng.uniform(-0.25, 0.25) if rng.random() < self.cfg.mutation_rate else x
        return BiomeGenome(g.biome, m(g.w_height), m(g.w_noise), m(g.w_lat), m(g.w_magic))
