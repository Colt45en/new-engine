from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import random

from .nexus_types import Vec3, WorldBiome


@dataclass
class Agent:
    agent_id: str
    position: Vec3
    biome: WorldBiome
    chunk_id: str
    magic_affinity: float
    story_context: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "position": self.position.to_dict(),
            "biome": self.biome.value,
            "chunk_id": self.chunk_id,
            "magic_affinity": float(self.magic_affinity),
            "story_context": list(self.story_context),
        }


class AgentFactory:
    def __init__(self, *, seed: int = 12345) -> None:
        self.seed = int(seed)
        self.rng = random.Random(self.seed)
        self.agents: Dict[str, Agent] = {}

    def spawn_agent(
        self,
        *,
        position: Vec3,
        biome: WorldBiome,
        chunk_id: str,
        story_context: List[str],
        magic_affinity: float,
    ) -> str:
        aid = str(uuid.uuid4())
        self.agents[aid] = Agent(
            agent_id=aid,
            position=position,
            biome=biome,
            chunk_id=chunk_id,
            magic_affinity=float(magic_affinity),
            story_context=list(story_context),
        )
        return aid

    def despawn_agent(self, agent_id: str) -> None:
        self.agents.pop(agent_id, None)

    def list_agents(self, *, chunk_id: Optional[str] = None) -> List[Agent]:
        if not chunk_id:
            return list(self.agents.values())
        return [a for a in self.agents.values() if a.chunk_id == chunk_id]
