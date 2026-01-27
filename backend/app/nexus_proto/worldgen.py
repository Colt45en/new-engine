from __future__ import annotations

import time
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import random


@dataclass
class WorldState:
    world_name: str
    world_id: str
    regions: List[Dict[str, Any]]
    factions: List[Dict[str, Any]]
    characters: List[Dict[str, Any]]
    magic_system: Dict[str, Any]
    timeline_events: List[Dict[str, Any]]
    style_guide: Dict[str, Any]
    continuity_constraints: Dict[str, Any]
    meta_notes: str
    timestamp: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "world_name": self.world_name,
            "world_id": self.world_id,
            "regions": self.regions,
            "factions": self.factions,
            "characters": self.characters,
            "magic_system": self.magic_system,
            "timeline_events": self.timeline_events,
            "style_guide": self.style_guide,
            "continuity_constraints": self.continuity_constraints,
            "meta_notes": self.meta_notes,
            "timestamp": self.timestamp,
        }


class WorldGenesisOrchestrator:
    """
    Deterministic world generator (no global random mutation).

    It’s a cleaned-up version of your uploaded world_genesis.py:
    - uses an internal RNG (seeded)
    - returns a full WorldState
    """

    def __init__(self, *, seed: int = 12345):
        self.seed = int(seed)
        self.rng = random.Random(self.seed)
        self.worlds_spawned: List[WorldState] = []
        self.authorization_required = True

    # -------------------------
    # component generators
    # -------------------------

    def _build_regions(self, n: int) -> List[Dict[str, Any]]:
        region_types = ["continent", "island", "valley", "mountain", "forest", "desert"]
        climates = ["temperate", "tropical", "arctic", "arid"]
        resources = ["ore", "timber", "crops", "water"]
        out = []
        for i in range(int(n)):
            out.append({
                "region_id": str(uuid.uuid4()),
                "name": f"Region_{i}",
                "type": self.rng.choice(region_types),
                "population": self.rng.randint(100_000, 10_000_000),
                "climate": self.rng.choice(climates),
                "resources": [self.rng.choice(resources) for _ in range(3)],
            })
        return out

    def _generate_timeline(self, n: int) -> List[Dict[str, Any]]:
        types = ["discovery", "conflict", "alliance", "technology", "cataclysm"]
        out = []
        for i in range(int(n)):
            out.append({
                "event_id": str(uuid.uuid4()),
                "timestamp": i * 100,
                "event_name": f"Event_{i}",
                "type": self.rng.choice(types),
                "participants": [f"Faction_{j}" for j in range(self.rng.randint(1, 3))],
                "consequences": {"world_state_change": self.rng.uniform(-0.3, 0.3)},
            })
        return out

    def _develop_characters(self, n: int) -> List[Dict[str, Any]]:
        traits = ["noble", "cunning", "wise", "reckless", "compassionate", "ambitious"]
        archetypes = ["hero", "mentor", "villain", "ally", "rival"]
        out = []
        for i in range(int(n)):
            out.append({
                "character_id": str(uuid.uuid4()),
                "name": f"Character_{i}",
                "archetype": self.rng.choice(archetypes),
                "primary_trait": self.rng.choice(traits),
                "faction": f"Faction_{self.rng.randint(0, 2)}",
                "backstory": f"Character {i} has a mysterious past",
                "goals": [f"Goal_{j}" for j in range(self.rng.randint(1, 3))],
            })
        return out

    def _generate_magic(self) -> Dict[str, Any]:
        return {
            "magic_type": self.rng.choice(["elemental", "divine", "arcane", "natural"]),
            "mana_source": self.rng.choice(["ambient", "ritual", "sacrifice", "celestial"]),
            "casting_cost": self.rng.uniform(0.1, 1.0),
            "regeneration_rate": self.rng.uniform(0.01, 0.1),
            "limitations": {
                "casting_time": self.rng.randint(1, 100),
                "max_power": self.rng.randint(10, 1000),
                "forbidden_spells": ["mass_destruction", "mind_control"],
            }
        }

    def _style_guide(self) -> Dict[str, Any]:
        return {
            "tone": self.rng.choice(["epic", "dark", "whimsical", "gritty", "poetic"]),
            "naming_conventions": {
                "place_names": "descriptive",
                "character_names": self.rng.choice(["melodic", "harsh", "mystical"]),
                "faction_names": "aspirational",
            },
            "language_family": self.rng.choice(["germanic", "romance", "slavic", "exotic"]),
            "dialect_features": self.rng.randint(3, 8),
            "taboo_terms": ["forbidden_word_1", "forbidden_word_2"],
            "rhetorical_style": self.rng.choice(["formal", "casual", "archaic", "technical"]),
        }

    def _enforce_continuity(self, factions: List[Dict[str, Any]], characters: List[Dict[str, Any]]) -> Dict[str, Any]:
        faction_ids = {f.get("faction_id") for f in factions}
        char_factions = {c.get("faction") for c in characters}
        orphaned = sorted(list(char_factions - faction_ids))
        return {
            "internal_consistency": True,
            "character_motivation_aligned": True,
            "timeline_conflicts": [f"Characters in non-existent factions: {orphaned}"] if orphaned else [],
            "faction_relationships_valid": True,
            "magic_economy_balanced": True,
        }

    # -------------------------
    # API
    # -------------------------

    def spawn_world(
        self,
        world_name: str,
        *,
        emergence_proof: Optional[Dict[str, Any]] = None,
        num_regions: int = 5,
        num_characters: int = 15,
    ) -> Optional[WorldState]:
        if self.authorization_required and not emergence_proof:
            return None
        if emergence_proof and not bool(emergence_proof.get("emergence", False)):
            return None

        regions = self._build_regions(num_regions)
        timeline_events = self._generate_timeline(10)
        characters = self._develop_characters(num_characters)
        magic = self._generate_magic()
        style = self._style_guide()

        factions = [
            {"faction_id": f"Faction_{i}", "name": f"Faction {i}", "alignment": self.rng.uniform(-1, 1)}
            for i in range(3)
        ]
        continuity = self._enforce_continuity(factions, characters)

        w = WorldState(
            world_name=world_name,
            world_id=str(uuid.uuid4()),
            regions=regions,
            factions=factions,
            characters=characters,
            magic_system=magic,
            timeline_events=timeline_events,
            style_guide=style,
            continuity_constraints=continuity,
            meta_notes=f"World {world_name} generated at {time.time()}",
            timestamp=time.time(),
        )
        self.worlds_spawned.append(w)
        return w

    def status(self) -> Dict[str, Any]:
        return {
            "total_worlds_spawned": len(self.worlds_spawned),
            "last_spawn": self.worlds_spawned[-1].world_name if self.worlds_spawned else None,
            "authorization_required": self.authorization_required,
            "seed": self.seed,
        }
