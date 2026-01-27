import random
from enum import Enum
from typing import Any, Dict, List, Optional


class WorldBiome(Enum):
    FOREST = "forest"
    DESERT = "desert"
    MOUNTAIN = "mountain"
    OCEAN = "ocean"
    TUNDRA = "tundra"
    SWAMP = "swamp"


class AdvancedWorldGenerator:
    """Simple but effective world generator"""

    generated_worlds: Dict[str, Dict[str, Any]]

    def __init__(self) -> None:
        # world_id -> world_data dict
        self.generated_worlds = {}

    def generate_world(self, world_id: str, name: str, seed: Optional[int] = None) -> Dict[str, Any]:
        """Generate a world with AI-inspired features"""
        # Allow seed=0 (don't treat it as falsy)
        if seed is None:
            seed = random.randint(0, 2**31 - 1)

        # Use a local RNG so we don't mess with global randomness elsewhere
        rng = random.Random(seed)

        # Simple biome selection based on seed
        biomes: List[WorldBiome] = list(WorldBiome)
        biome: WorldBiome = rng.choice(biomes)

        # Generate story beats
        story_beats: List[str] = self._generate_story_beats(biome, seed)

        # Generate chunks
        chunks: List[Dict[str, Any]] = self._generate_chunks(world_id, biome, seed, story_beats)

        # Calculate metrics
        total_poi: int = sum(int(chunk["poi_count"]) for chunk: Dict[str, Any] in chunks)
        total_npcs: int = sum(int(chunk["npc_population"]) for chunk: Dict[str, Any] in chunks)
        avg_coherence: float = (sum(float(chunk["coherence_score"]) for chunk: Dict[str, Any] in chunks) / len(chunks)) if chunks else 0.5

        world_data: Dict[str, Any] = {
            "id": world_id,
            "name": name,
            "seed": seed,
            "biome": biome.value,
            "story_beats": story_beats,
            "chunks": chunks,
            "metrics": {
                "total_chunks": len(chunks),
                "total_poi": total_poi,
                "total_npcs": total_npcs,
                "avg_coherence": avg_coherence,
                "thermodynamic_state": "equilibrium",
                "system_entropy": 0.5,
            },
            "ai_evolution": {
                "compression_ratio": 0.7,
                "memory_size": 0,
            },
        }

        self.generated_worlds[world_id] = world_data
        return world_data

    def _generate_story_beats(self, biome: WorldBiome, seed: int) -> List[str]:
        """Generate narrative elements"""
        rng = random.Random(seed)

        templates: Dict[WorldBiome, List[str]] = {
            WorldBiome.FOREST: [
                "Ancient trees whisper secrets of forgotten civilizations",
                "Hidden groves contain portals to other realms",
                "Forest spirits guide lost travelers",
            ],
            WorldBiome.DESERT: [
                "Sandstorms reveal buried treasures and ancient ruins",
                "Oasis towns harbor mysterious merchants",
            ],
            WorldBiome.MOUNTAIN: [
                "Mountain peaks touch the clouds, home to sky spirits",
                "Deep caverns hold crystals of immense power",
            ],
            WorldBiome.OCEAN: [
                "Stormy seas hide underwater kingdoms",
                "Islands appear and disappear with the tides",
            ],
            WorldBiome.TUNDRA: [
                "Endless snow fields conceal nomadic tribes",
                "Aurora lights reveal glimpses of other worlds",
            ],
            WorldBiome.SWAMP: [
                "Misty marshes hide alchemical secrets",
                "Will-o'-wisps lead to forgotten treasures",
            ],
        }

        beats: List[str] = templates.get(biome, ["A mysterious place with untold stories"])
        return rng.sample(beats, min(3, len(beats)))

    def _generate_chunks(
        self,
        world_id: str,
        biome: WorldBiome,
        seed: int,
        story_beats: List[str],
    ) -> List[Dict[str, Any]]:
        """Generate chunks for the world"""
        chunks: List[Dict[str, Any]] = []

        # Deterministic per-world chunk generation (stable results for same seed)
        # derive chunk seeds from world seed + coordinates (keep deterministic); avoid unused rng
        for x: int in range(-1, 2):
            for z: int in range(-1, 2):
                chunk_id: str = f"{world_id}_chunk_{x}_{z}"
                chunk_seed: int = seed + x * 1000 + z * 100

                # Use chunk-specific RNG so each chunk is deterministic and isolated
                rng = random.Random(chunk_seed)

                chunk: Dict[str, Any] = {
                    "id": chunk_id,
                    "biome": biome.value,
                    "seed": chunk_seed,
                    "bounds": {
                        "min": {"x": x * 100, "y": -50, "z": z * 100},
                        "max": {"x": (x + 1) * 100, "y": 150, "z": (z + 1) * 100},
                    },
                    "terrain_detail": rng.uniform(0.3, 0.9),
                    "story_beats": story_beats[:2],
                    "npc_population": rng.randint(5, 50),
                    "poi_count": rng.randint(1, 10),
                    "coherence_score": rng.uniform(0.4, 0.9),
                    "magic_density": rng.uniform(0.1, 0.8),
                }

                chunks.append(chunk)

        return chunks

    def get_world(self, world_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve generated world data"""
        return self.generated_worlds.get(world_id)


# Global world generator instance
world_generator: AdvancedWorldGenerator = AdvancedWorldGenerator()


if __name__ == "__main__":
    w: Dict[str, Any] = world_generator.generate_world("world_001", "NexusPrime", seed=12345)
    print("Generated:", w["name"], "| biome:", w["biome"], "| chunks:", w["metrics"]["total_chunks"])
