from __future__ import annotations

import argparse
import json
import os
from typing import Any, Dict, Optional

from .runtime import NexusRuntime, RuntimeConfig
from .persistence import SQLiteStore


def _print(obj: Any, *, pretty: bool = True) -> None:
    if pretty:
        print(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False))
    else:
        print(json.dumps(obj, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="nexus",
        description="Nexus Prototype (CLI + Logs + SQLite + Replay + SSE-ready events)",
    )
    p.add_argument("--seed", type=int, default=12345, help="Deterministic seed")
    p.add_argument("--log", type=str, default=None, help="Optional JSONL log file path")
    p.add_argument("--store", type=str, default=None, help="Optional SQLite db path (enables persistence)")
    p.add_argument("--run", type=str, default=None, help="Optional run_id to load (requires --store)")
    p.add_argument("--json", action="store_true", help="Output compact JSON (no pretty print)")

    sp = p.add_subparsers(dest="cmd", required=True)

    sp.add_parser("status", help="Show runtime status")

    sp_observer = sp.add_parser("observer", help="Set observer position (drives streaming)")
    sp_observer.add_argument("x", type=float)
    sp_observer.add_argument("y", type=float)
    sp_observer.add_argument("z", type=float)

    sp_step = sp.add_parser("step", help="Advance simulation")
    sp_step.add_argument("--n", type=int, default=1)

    sp_spawn = sp.add_parser("spawn-world", help="Spawn a world (policy + keeper-gated)")
    sp_spawn.add_argument("name", type=str)
    sp_spawn.add_argument("--regions", type=int, default=5)
    sp_spawn.add_argument("--chars", type=int, default=15)

    sp.add_parser("chunks", help="List chunks")

    sp_meta = sp.add_parser("chunk-meta", help="Show chunk metadata (if generated)")
    sp_meta.add_argument("chunk_id", type=str)

    sp_agents = sp.add_parser("agents", help="List agents")
    sp_agents.add_argument("--chunk", type=str, default=None)

    sp_logs = sp.add_parser("logs", help="Tail logs")
    sp_logs.add_argument("--n", type=int, default=50)

    sp_export = sp.add_parser("export", help="Export snapshot JSON")
    sp_export.add_argument("--out", type=str, required=True)

    sp_runs = sp.add_parser("runs", help="List stored runs (requires --store)")

    sp_trace = sp.add_parser("trace", help="Export command trace to JSON (requires --store)")
    sp_trace.add_argument("--out", type=str, required=True)

    sp_replay = sp.add_parser("replay", help="Replay a stored run trace into a new snapshot (requires --store)")
    sp_replay.add_argument("--run", type=str, required=True, help="run_id to replay")
    sp_replay.add_argument("--out", type=str, required=True, help="snapshot output path")
    sp_replay.add_argument("--seed", type=int, default=None, help="override seed (defaults to stored run seed)")

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    pretty = not args.json

    cfg = RuntimeConfig(seed=args.seed, log_path=args.log, store_path=args.store, run_id=args.run)
    rt = NexusRuntime(cfg)

    try:
        if args.cmd == "status":
            _print(rt.status(), pretty=pretty)
            return 0

        if args.cmd == "observer":
            _print(rt.set_observer(args.x, args.y, args.z), pretty=pretty)
            return 0

        if args.cmd == "step":
            _print(rt.step(args.n), pretty=pretty)
            return 0

        if args.cmd == "spawn-world":
            _print(rt.spawn_world(args.name, num_regions=args.regions, num_characters=args.chars), pretty=pretty)
            return 0

        if args.cmd == "chunks":
            _print(rt.list_chunks(), pretty=pretty)
            return 0

        if args.cmd == "chunk-meta":
            _print(rt.chunk_metadata(args.chunk_id), pretty=pretty)
            return 0

        if args.cmd == "agents":
            _print(rt.list_agents(chunk_id=args.chunk), pretty=pretty)
            return 0

        if args.cmd == "logs":
            _print(rt.logs_tail(args.n), pretty=pretty)
            return 0

        if args.cmd == "export":
            snap = rt.export_snapshot()
            os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(snap, f, indent=2, ensure_ascii=False)
            _print({"ok": True, "out": args.out}, pretty=pretty)
            return 0

        if args.cmd == "runs":
            if not args.store:
                raise SystemExit("runs requires --store path")
            st = SQLiteStore(args.store)
            out = [r.__dict__ for r in st.list_runs()]
            st.close()
            _print(out, pretty=pretty)
            return 0

        if args.cmd == "trace":
            if not (args.store and rt.run):
                raise SystemExit("trace requires --store and a run (auto-created).")
            trace = rt.export_trace()
            os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(trace, f, indent=2, ensure_ascii=False)
            _print({"ok": True, "out": args.out, "commands": len(trace), "run_id": rt.run.run_id}, pretty=pretty)
            return 0

        if args.cmd == "replay":
            if not args.store:
                raise SystemExit("replay requires --store path")
            st = SQLiteStore(args.store)
            run = st.get_run(args.run)
            if not run:
                st.close()
                raise SystemExit("run_id not found")
            trace = st.read_commands(args.run)
            seed = int(args.seed if args.seed is not None else run.seed)
            st.close()

            replay_rt = NexusRuntime.replay_trace(trace, seed=seed, store_path=None)
            snap = replay_rt.export_snapshot()
            os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(snap, f, indent=2, ensure_ascii=False)
            _print({"ok": True, "out": args.out, "seed": seed, "commands": len(trace)}, pretty=pretty)
            return 0

        raise RuntimeError(f"Unhandled cmd: {args.cmd}")
    finally:
        rt.close()


if __name__ == "__main__":
    raise SystemExit(main())
