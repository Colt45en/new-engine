from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
import json
import time

from .types import Vec3, ChunkState, ChunkRecord, AABB, WorldBiome
from .eventlog import EventLogger
from .keeper import KeeperEngine
from .worldgen import WorldGenesisOrchestrator, WorldState
from .streaming import StreamingManager
from .agents import AgentFactory, Agent
from .integration import WorldBuilderStub, StreamingAwareWorldGenerator
from .persistence import SQLiteStore, RunInfo
from .eventbus import EventBus, BusEvent
from .policy import PolicyRegistry, PolicyDecision
from .gateway import ProofState, validate_event, validate_chain, normalize_gateway_payload
from .observation_operator import ObservationOperator


@dataclass
class RuntimeConfig:
    gateway_max_age_s: int = 7 * 24 * 3600  # max age for gateway events (seconds)

    seed: int = 12345
    log_path: Optional[str] = None
    store_path: Optional[str] = None
    run_id: Optional[str] = None  # if provided, loads that run (or creates it)


class NexusRuntime:
    """
    Single-process runtime for:
    - Keeper gating (policy-controlled)
    - World genesis (authorized)
    - Streaming + chunk metadata
    - Agent spawning in ACTIVE chunks
    - Structured JSON logs (memory + optional JSONL file)
    - SQLite persistence (worlds/chunks/agents/events/command trace)
    - Ordered event bus (for SSE)
    - Replayable runs (command trace)
    """

    def __init__(self, cfg: RuntimeConfig, *, event_bus: Optional[EventBus] = None):
        self.cfg = cfg
        self.log = EventLogger(file_path=cfg.log_path)
        self.event_bus = event_bus or EventBus()

        self.store: Optional[SQLiteStore] = SQLiteStore(cfg.store_path) if cfg.store_path else None
        self.run: Optional[RunInfo] = None
        if self.store:
            self.run = self.store.create_run(seed=cfg.seed, run_id=cfg.run_id)

        # deterministic engines
        self.keeper = KeeperEngine(seed=cfg.seed)
        self.worldgen = WorldGenesisOrchestrator(seed=cfg.seed)
        self.streaming = StreamingManager(seed=cfg.seed)
        self.agents = AgentFactory(seed=cfg.seed)
        self.builder = WorldBuilderStub(seed=cfg.seed)
        self.integrator = StreamingAwareWorldGenerator(self.streaming, self.builder, self.agents, seed=cfg.seed)
        self.advanced = AdvancedWorldPipeline(seed=cfg.seed, streaming=self.streaming, integrator=self.integrator)
        self.world_bundles: Dict[str, Dict[str, Any]] = {}

        self.worlds: Dict[str, WorldState] = {}

        # policy
        self.policy = PolicyRegistry()
        self._register_default_policies()

        # observation operator (F_obs tiers)
        self.observation = ObservationOperator()

        # gateway proof-chain state: per stream_type
        self._proof_state: Dict[str, ProofState] = {}
        if self.store and self.run:
            try:
                ps = self.store.read_proof_state(self.run.run_id)
                for stream_type, row in ps.items():
                    self._proof_state[str(stream_type)] = ProofState(last_seq=int(row["last_seq"]), last_hash=str(row["last_hash"]))
            except Exception:
                # keep empty state
                pass

        # command trace seq
        self._cmd_seq = 0

        self._emit("runtime_init", seed=cfg.seed, log_path=cfg.log_path, store_path=cfg.store_path, run_id=(self.run.run_id if self.run else None))

        # load persisted state (if run_id exists)
        if self.store and self.run:
            self._load_persisted_state()

    def close(self) -> None:
        if self.store:
            self.store.close()

    # -----------------------
    # policy
    # -----------------------

    def _register_default_policies(self) -> None:
        # spawn-world requires keeper authorization, but other actions are allowed by default
        def keeper_check(ctx: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
            action = ctx.get("action", "unknown")
            allowed, reason, audit = self.keeper.authorize(action, ctx.get("context", {}))
            return allowed, reason, audit

        self.policy.register("spawn_world", keeper_check)
        # future: register destructive ops with stricter checks

    # -----------------------
    # internal emit
    # -----------------------

    def _emit(self, event_type: str, **data: Any) -> Dict[str, Any]:
        # log (memory + optional file)
        e = self.log.emit(event_type, **data)

        # persist + bus ordering
        ev_id = None
        if self.store and self.run:
            ev_id = self.store.append_event(self.run.run_id, e.t, e.type, e.data)

        # bus event id uses persisted id if available, else 0
        bus_ev = BusEvent(id=int(ev_id or 0), t=float(e.t), type=e.type, data=e.data)
        self.event_bus.publish(bus_ev)

        return {"t": e.t, "type": e.type, "data": e.data, "id": int(ev_id or 0)}

    def _trace(self, cmd: str, args: Dict[str, Any]) -> None:
        self._cmd_seq += 1
        if self.store and self.run:
            self.store.append_command(self.run.run_id, self._cmd_seq, time.time(), cmd, args)

    # -----------------------
    # persistence load
    # -----------------------

    def _load_persisted_state(self) -> None:
        assert self.store and self.run
        # worlds
        worlds = self.store.load_worlds(self.run.run_id)
        for wid, wjson in worlds.items():
            bundle = wjson.get('bundle')
            if bundle:
                self.world_bundles[wid] = bundle
            # best-effort reconstruction
            self.worlds[wid] = WorldState(
                world_name=wjson["world_name"],
                world_id=wjson["world_id"],
                regions=wjson["regions"],
                factions=wjson["factions"],
                characters=wjson["characters"],
                magic_system=wjson["magic_system"],
                timeline_events=wjson["timeline_events"],
                style_guide=wjson["style_guide"],
                continuity_constraints=wjson["continuity_constraints"],
                meta_notes=wjson["meta_notes"],
                timestamp=float(wjson["timestamp"]),
            )
        # chunks + metadata
        chunks = self.store.load_chunks(self.run.run_id)
        for cid, rec in chunks.items():
            aabb = AABB.from_dict(rec["aabb"])
            chunk_rec = ChunkRecord(chunk_id=cid, aabb=aabb, state=ChunkState(rec["state"]), state_ticks=0)
            self.streaming.chunks[cid] = chunk_rec
            if rec["metadata"]:
                # store metadata in integrator cache
                self.integrator.generated_chunks[cid] = self._metadata_from_dict(rec["metadata"])

        # agents
        agents = self.store.load_agents(self.run.run_id)
        for aid, ajson in agents.items():
            # reconstruct Agent object through factory registry
            pos = Vec3.from_dict(ajson["position"])
            biome = WorldBiome(ajson["biome"])
            self.agents.agents[aid] = Agent(
                agent_id=aid,
                position=pos,
                biome=biome,
                chunk_id=ajson["chunk_id"],
                magic_affinity=float(ajson["magic_affinity"]),
                story_context=list(ajson["story_context"]),
            )
            self.integrator.spawned_agents.setdefault(ajson["chunk_id"], []).append(aid)

        self._emit("state_loaded", worlds=len(self.worlds), chunks=len(self.streaming.chunks), agents=len(self.agents.agents))

    def _metadata_from_dict(self, d: Dict[str, Any]):
        from .types import ChunkMetadata, WorldBiome, AABB
        return ChunkMetadata(
            chunk_id=d["chunk_id"],
            biome=WorldBiome(d["biome"]),
            seed=int(d["seed"]),
            aabb=AABB.from_dict(d["aabb"]),
            terrain_detail=float(d["terrain_detail"]),
            story_beats=list(d["story_beats"]),
            npc_population=int(d["npc_population"]),
            poi_count=int(d["poi_count"]),
            coherence_score=float(d["coherence_score"]),
            magic_density=float(d["magic_density"]),
        )

    # -----------------------
    # actions
    # -----------------------

    def set_observer(self, x: float, y: float, z: float) -> Dict[str, Any]:
        self._trace("observer", {"x": x, "y": y, "z": z})
        p = Vec3(float(x), float(y), float(z))
        self.streaming.set_observer(p)
        self._emit("observer_set", position=p.to_dict())
        return {"position": p.to_dict()}

    def step(self, n: int = 1) -> Dict[str, Any]:
        self._trace("step", {"n": n})
        n = max(1, int(n))
        summary: Dict[str, Any] = {"steps": n, "chunk_transitions": 0, "spawns": 0, "despawns": 0}

        for _ in range(n):
            keeper_metrics = self.keeper.step()
            stream_stats = self.streaming.step()

            spawns_this = 0
            despawns_this = 0

            for cid, rec in list(self.streaming.chunks.items()):
                # metadata generation
                if rec.state in (ChunkState.LOADED_WARM, ChunkState.ACTIVE) and cid not in self.integrator.generated_chunks:
                    meta = self.integrator.generate_chunk(cid, rec.aabb)
                    self._emit("chunk_generated", chunk_id=cid, metadata=meta.to_dict())
                    self._persist_chunk(rec, meta.to_dict())

                # agent spawning
                if rec.state == ChunkState.ACTIVE:
                    if cid not in self.integrator.spawned_agents:
                        spawned = self.integrator.spawn_agents_in_chunk(cid)
                        if spawned:
                            spawns_this += len(spawned)
                            self._emit("agents_spawned", chunk_id=cid, count=len(spawned), agent_ids=spawned)
                            for aid in spawned:
                                self._persist_agent(aid)

                # cleanup when unloaded
                if rec.state == ChunkState.UNLOADED:
                    if cid in self.integrator.spawned_agents or cid in self.integrator.generated_chunks:
                        existing = list(self.integrator.spawned_agents.get(cid, []))
                        self.integrator.cleanup_chunk(cid)
                        if existing:
                            despawns_this += len(existing)
                            self._emit("agents_despawned", chunk_id=cid, count=len(existing), agent_ids=existing)
                            for aid in existing:
                                self._delete_agent(aid)
                        self._emit("chunk_unloaded_cleanup", chunk_id=cid)
                        # persist chunk state without metadata (removed)
                        self._persist_chunk(rec, None)

                # persist chunk state each tick (cheap for prototype)
                self._persist_chunk(rec, self.integrator.generated_chunks.get(cid).to_dict() if cid in self.integrator.generated_chunks else None)

            summary["chunk_transitions"] += int(stream_stats.get("transitions", 0))
            summary["spawns"] += spawns_this
            summary["despawns"] += despawns_this
            self._emit("tick", keeper=keeper_metrics, streaming=stream_stats, spawns=spawns_this, despawns=despawns_this)

        return summary

    def spawn_world(self, world_name: str, *, num_regions: int = 5, num_characters: int = 15) -> Dict[str, Any]:
        self._trace("spawn_world", {"world_name": world_name, "num_regions": num_regions, "num_characters": num_characters})

        decision = self.policy.evaluate("spawn_world", {"action": "spawn_world", "context": {"world_name": world_name}})
        self._emit("policy_decision", action="spawn_world", allowed=decision.allowed, reason=decision.reason, audit=decision.audit)

        if not decision.allowed:
            return {"ok": False, "reason": decision.reason, "audit": decision.audit}

        # keeper proof is in the check audit
        proof = decision.audit["checks"][0]["audit"]["proof"]

        w = self.worldgen.spawn_world(
            world_name,
            emergence_proof=proof,
            num_regions=num_regions,
            num_characters=num_characters,
        )
        if not w:
            return {"ok": False, "reason": "worldgen_denied", "audit": decision.audit}

        self.worlds[w.world_id] = w
        self._emit("world_spawned", world_id=w.world_id, world_name=w.world_name)

# Advanced bundle (9 chunks, themed biomes, narrative beats, thermodynamic analysis)
bundle = self.advanced.build_world_chunks(world_id=w.world_id, world_name=w.world_name, center_chunk="C_0_0")
bundle_dict = bundle.to_dict()
self.world_bundles[w.world_id] = bundle_dict

world_dict = w.to_dict()
world_dict["bundle"] = bundle_dict

if self.store and self.run:
    self.store.upsert_world(self.run.run_id, w.world_id, w.world_name, world_dict)

return {"ok": True, "world": world_dict}


    # -----------------------
    # persistence helpers
    # -----------------------

    def _persist_chunk(self, rec: ChunkRecord, meta_json: Optional[Dict[str, Any]]) -> None:
        if not (self.store and self.run):
            return
        self.store.upsert_chunk(
            self.run.run_id,
            rec.chunk_id,
            state=rec.state.value,
            aabb_json=rec.aabb.to_dict(),
            metadata_json=meta_json,
        )

    def _persist_agent(self, agent_id: str) -> None:
        if not (self.store and self.run):
            return
        a = self.agents.agents.get(agent_id)
        if not a:
            return
        self.store.upsert_agent(self.run.run_id, a.agent_id, a.chunk_id, a.to_dict())

    def _delete_agent(self, agent_id: str) -> None:
        if not (self.store and self.run):
            return
        self.store.delete_agent(self.run.run_id, agent_id)

    # -----------------------
    # queries
    # -----------------------





    # -----------------------
    # gateway ingestion (GWP v1)
    # -----------------------

    def ingest_gateway(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ingest NovaOmega / external events with proof chaining.
        Emits:
          - gateway.event (preserves payload unchanged)
          - obs.tier (F_obs tier output)
        """
        events, mode = normalize_gateway_payload(body)
        accepted = 0
        rejected = 0
        errors: List[Dict[str, Any]] = []

        for i, ev in enumerate(events):
            ok, reason = validate_event(ev, max_age_s=int(self.cfg.gateway_max_age_s))
            if not ok:
                rejected += 1
                errors.append({"index": i, "reason": reason})
                continue

            stream = str(ev["stream_type"])
            state = self._proof_state.get(stream, ProofState())
            ok2, reason2, new_state = validate_chain(ev, state)
            if not ok2:
                rejected += 1
                errors.append({"index": i, "reason": reason2})
                continue

            # commit proof state (memory + sqlite)
            self._proof_state[stream] = new_state
            if self.store and self.run:
                try:
                    self.store.upsert_proof_state(self.run.run_id, stream, new_state.last_seq, new_state.last_hash)
                except Exception:
                    pass

            # emit gateway event (ordered + persisted)
            self._emit(
                "gateway.event",
                stream_type=stream,
                gw_event_type=str(ev["event_type"]),
                ts=float(ev["ts"]),
                payload=ev.get("payload"),
                proof=ev.get("proof"),
            )

            # observation tier output
            try:
                urc_snapshot = {"keeper_state": getattr(self.keeper, "state", "")}
                obs = self.observation.f_obs(
                    ev,
                    urc_snapshot=urc_snapshot,
                    lex_snapshot=None,
                    memory_state=self.logs_tail(50),
                )
                self._emit(
                    "obs.tier",
                    source="gateway",
                    tier=int(obs.tier),
                    f_obs=obs.f_obs,
                    suggested_action=obs.suggested_action,
                    notes=obs.notes,
                )
            except Exception as e:
                self._emit("obs.error", source="gateway", error=str(e))

            accepted += 1

        return {
            "ok": True,
            "mode": mode,
            "accepted": accepted,
            "rejected": rejected,
            "errors": errors,
            "last_seq": {k: v.last_seq for k, v in self._proof_state.items()},
            "last_hash": {k: v.last_hash for k, v in self._proof_state.items()},
        }


    def status(self) -> Dict[str, Any]:
        active_chunks = [c.chunk_id for c in self.streaming.chunks.values() if c.state == ChunkState.ACTIVE]
        return {
            "seed": self.cfg.seed,
            "run_id": (self.run.run_id if self.run else None),
            "keeper": {
                "cycle": self.keeper.cycle,
                "ethics_alignment": self.keeper.ethics_alignment,
                "stability": self.keeper.stability,
                "coherence": self.keeper.coherence,
                "thresholds": {
                    "min_ethics": self.keeper.min_ethics,
                    "min_stability": self.keeper.min_stability,
                    "min_coherence": self.keeper.min_coherence,
                },
            },
            "worldgen": self.worldgen.status(),
            "worlds": {"count": len(self.worlds), "ids": list(self.worlds.keys()), "bundles": list(self.world_bundles.keys())},
            "streaming": {
                "observer": self.streaming.observer.to_dict(),
                "chunk_count": len(self.streaming.chunks),
                "active_chunks": active_chunks,
            },
            "agents": {"count": len(self.agents.agents)},
            "persistence": {"enabled": bool(self.store), "store_path": self.cfg.store_path},
        }

    def list_chunks(self) -> List[Dict[str, Any]]:
        return [rec.to_dict() for rec in self.streaming.chunks.values()]

    def chunk_metadata(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        m = self.integrator.generated_chunks.get(chunk_id)
        return m.to_dict() if m else None

    def list_agents(self, *, chunk_id: Optional[str] = None) -> List[Dict[str, Any]]:
        return [a.to_dict() for a in self.agents.list_agents(chunk_id=chunk_id)]

    def logs_tail(self, n: int = 100) -> List[Dict[str, Any]]:
        return self.log.tail(n)

    
def get_world_bundle(self, world_id: str) -> Optional[Dict[str, Any]]:
    return self.world_bundles.get(world_id)

def export_snapshot(self) -> Dict[str, Any]:
        return {
            "status": self.status(),
            "chunks": self.list_chunks(),
            "worlds": {wid: w.to_dict() for wid, w in self.worlds.items()},
            "world_bundles": dict(self.world_bundles),
            "agents": self.list_agents(),
            "log_tail": self.logs_tail(200),
        }

    # -----------------------
    # replay
    # -----------------------

    def export_trace(self) -> List[Dict[str, Any]]:
        if not (self.store and self.run):
            return []
        return self.store.read_commands(self.run.run_id)

    @staticmethod
    def replay_trace(trace: List[Dict[str, Any]], *, seed: int, store_path: Optional[str] = None) -> "NexusRuntime":
        # new runtime; new run_id
        rt = NexusRuntime(RuntimeConfig(seed=seed, store_path=store_path))
        for item in trace:
            cmd = item["cmd"]
            args = item["args"]
            if cmd == "observer":
                rt.set_observer(args["x"], args["y"], args["z"])
            elif cmd == "step":
                rt.step(args["n"])
            elif cmd == "spawn_world":
                rt.spawn_world(args["world_name"], num_regions=args["num_regions"], num_characters=args["num_characters"])
            else:
                rt._emit("replay_unknown_cmd", cmd=cmd, args=args)
        rt._emit("replay_complete", commands=len(trace))
        return rt
