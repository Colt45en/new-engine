from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import math
import random

from .nexus_types import Vec3, AABB, ChunkState, ChunkRecord


class StreamingManager:
    """
    Minimal streaming system:
    - holds chunks
    - updates their states based on an observer position
    - performs deterministic state transitions during simulation steps
    """

    def __init__(
        self,
        *,
        seed: int = 12345,
        chunk_size: float = 100.0,
        warm_radius: float = 180.0,
        active_radius: float = 120.0,
    ) -> None:
        self.seed = int(seed)
        self.rng = random.Random(self.seed)
        self.chunk_size = float(chunk_size)
        self.warm_radius = float(warm_radius)
        self.active_radius = float(active_radius)

        self.chunks: Dict[str, ChunkRecord] = {}
        self.observer = Vec3(0.0, 0.0, 0.0)

    def _chunk_coords(self, p: Vec3) -> Tuple[int, int]:
        cx = int(math.floor(p.x / self.chunk_size))
        cz = int(math.floor(p.z / self.chunk_size))
        return cx, cz

    def _chunk_id(self, cx: int, cz: int) -> str:
        return f"C_{cx}_{cz}"

    def ensure_chunk(self, cx: int, cz: int) -> ChunkRecord:
        cid: str = self._chunk_id(cx, cz)
        if cid in self.chunks:
            return self.chunks[cid]
        # AABB on XZ plane; y bounds are rough for prototype
        minv = Vec3(cx * self.chunk_size, -50.0, cz * self.chunk_size)
        maxv = Vec3((cx + 1) * self.chunk_size, 150.0, (cz + 1) * self.chunk_size)
        rec = ChunkRecord(chunk_id=cid, aabb=AABB(min=minv, max=maxv), state=ChunkState.UNLOADED, state_ticks=0)
        self.chunks[cid] = rec
        return rec

    def get_chunk(self, chunk_id: str) -> Optional[ChunkRecord]:
        return self.chunks.get(chunk_id)

    def set_observer(self, p: Vec3) -> None:
        self.observer: Vec3 = p

    def _distance_to_chunk_center(self, rec: ChunkRecord) -> float:
        return rec.aabb.center().distance_to(self.observer)

    def desired_state(self, rec: ChunkRecord) -> ChunkState:
        d: float = self._distance_to_chunk_center(rec)
        if d <= self.active_radius:
            return ChunkState.ACTIVE
        if d <= self.warm_radius:
            return ChunkState.LOADED_WARM
        return ChunkState.UNLOADED

    def plan_neighborhood(self, radius_chunks: int = 2) -> List[ChunkRecord]:
        cx, cz = self._chunk_coords(self.observer)
        out: List[ChunkRecord] = []
        r = int(radius_chunks)
        for dz in range(-r, r + 1):
            for dx in range(-r, r + 1):
                out.append(self.ensure_chunk(cx + dx, cz + dz))
        return out

    def step(self) -> Dict[str, int]:
        """
        Drives chunk state transitions with tiny deterministic delays:
        UNLOADED -> LOADING_META -> LOADING_ASSETS -> LOADED_WARM -> ACTIVE
        ACTIVE -> COOLING_DOWN -> LOADED_WARM -> UNLOADED  (based on distance)
        """
        touched: List[ChunkRecord] = self.plan_neighborhood(radius_chunks=3)

        counts: Dict[str, int] = {s.value: 0 for s in ChunkState}
        transitions = 0

        for rec in touched:
            want: ChunkState = self.desired_state(rec)
            rec.state_ticks += 1

            # transition machine
            if want == ChunkState.ACTIVE:
                if rec.state == ChunkState.UNLOADED:
                    rec.state = ChunkState.LOADING_META
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.LOADING_META and rec.state_ticks >= 1:
                    rec.state = ChunkState.LOADING_ASSETS
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.LOADING_ASSETS and rec.state_ticks >= 1:
                    rec.state = ChunkState.LOADED_WARM
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.LOADED_WARM and rec.state_ticks >= 1:
                    rec.state = ChunkState.ACTIVE
                    rec.state_ticks = 0
                    transitions += 1

            elif want == ChunkState.LOADED_WARM:
                if rec.state == ChunkState.ACTIVE:
                    rec.state = ChunkState.COOLING_DOWN
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.COOLING_DOWN and rec.state_ticks >= 1:
                    rec.state = ChunkState.LOADED_WARM
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.UNLOADED:
                    rec.state = ChunkState.LOADING_META
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.LOADING_META and rec.state_ticks >= 1:
                    rec.state = ChunkState.LOADING_ASSETS
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.LOADING_ASSETS and rec.state_ticks >= 1:
                    rec.state = ChunkState.LOADED_WARM
                    rec.state_ticks = 0
                    transitions += 1

            else:  # want UNLOADED
                if rec.state in (ChunkState.ACTIVE, ChunkState.LOADED_WARM):
                    rec.state = ChunkState.COOLING_DOWN
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state == ChunkState.COOLING_DOWN and rec.state_ticks >= 2:
                    rec.state = ChunkState.UNLOADED
                    rec.state_ticks = 0
                    transitions += 1
                elif rec.state in (ChunkState.LOADING_META, ChunkState.LOADING_ASSETS) and rec.state_ticks >= 1:
                    rec.state = ChunkState.UNLOADED
                    rec.state_ticks = 0
                    transitions += 1

            counts[rec.state.value] += 1

        return {"transitions": transitions, **{k: counts[k] for k in counts}}
