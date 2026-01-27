from __future__ import annotations

import json
import os
import sqlite3
import time
import uuid
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Tuple


SCHEMA_VERSION = 1


def _utc_ts() -> float:
    return time.time()


@dataclass(frozen=True)
class RunInfo:
    run_id: str
    seed: int
    created_at: float


class SQLiteStore:
    """
    SQLite persistence for:
    - runs
    - worlds (json)
    - chunks (state + aabb + metadata json)
    - agents (json)
    - events (ordered, json)
    - command trace (ordered, json)

    Design goals:
    - dead-simple; sqlite3 stdlib only
    - explicit transactions for durability
    - JSON blobs keep the prototype flexible
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")
        self._migrate()

    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass

    def _migrate(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL)"
        )
        cur.execute("SELECT v FROM meta WHERE k='schema_version'")
        row = cur.fetchone()
        if row is None:
            cur.execute("INSERT INTO meta(k,v) VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
            self.conn.commit()
        else:
            # future migration hook
            pass

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS runs(
              run_id TEXT PRIMARY KEY,
              seed INTEGER NOT NULL,
              created_at REAL NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS worlds(
              run_id TEXT NOT NULL,
              world_id TEXT NOT NULL,
              world_name TEXT NOT NULL,
              world_json TEXT NOT NULL,
              created_at REAL NOT NULL,
              PRIMARY KEY(run_id, world_id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks(
              run_id TEXT NOT NULL,
              chunk_id TEXT NOT NULL,
              state TEXT NOT NULL,
              aabb_json TEXT NOT NULL,
              metadata_json TEXT,
              updated_at REAL NOT NULL,
              PRIMARY KEY(run_id, chunk_id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS agents(
              run_id TEXT NOT NULL,
              agent_id TEXT NOT NULL,
              chunk_id TEXT NOT NULL,
              agent_json TEXT NOT NULL,
              updated_at REAL NOT NULL,
              PRIMARY KEY(run_id, agent_id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS events(
              run_id TEXT NOT NULL,
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              t REAL NOT NULL,
              type TEXT NOT NULL,
              data_json TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS command_trace(
              run_id TEXT NOT NULL,
              seq INTEGER NOT NULL,
              t REAL NOT NULL,
              cmd TEXT NOT NULL,
              args_json TEXT NOT NULL,
              PRIMARY KEY(run_id, seq)
            )
            """
        )


        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS proof_state(
              run_id TEXT NOT NULL,
              stream_type TEXT NOT NULL,
              last_seq INTEGER NOT NULL,
              last_hash TEXT NOT NULL,
              updated_at REAL NOT NULL,
              PRIMARY KEY(run_id, stream_type)
            )
            """
        )


        cur.execute("CREATE INDEX IF NOT EXISTS idx_events_run_id_id ON events(run_id, id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_cmd_run_id_seq ON command_trace(run_id, seq)")
        self.conn.commit()

    # ---------------- runs ----------------

    def create_run(self, *, seed: int, run_id: Optional[str] = None) -> RunInfo:
        rid = run_id or str(uuid.uuid4())
        ts = _utc_ts()
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO runs(run_id, seed, created_at) VALUES(?,?,?)",
                (rid, int(seed), float(ts)),
            )
        return RunInfo(run_id=rid, seed=int(seed), created_at=float(ts))

    def get_run(self, run_id: str) -> Optional[RunInfo]:
        cur = self.conn.cursor()
        cur.execute("SELECT run_id, seed, created_at FROM runs WHERE run_id=?", (run_id,))
        row = cur.fetchone()
        if not row:
            return None
        return RunInfo(run_id=row[0], seed=int(row[1]), created_at=float(row[2]))

    def list_runs(self, limit: int = 50) -> List[RunInfo]:
        cur = self.conn.cursor()
        cur.execute("SELECT run_id, seed, created_at FROM runs ORDER BY created_at DESC LIMIT ?", (int(limit),))
        out: List[RunInfo] = []
        for rid, seed, ts in cur.fetchall():
            out.append(RunInfo(run_id=rid, seed=int(seed), created_at=float(ts)))
        return out

    # ---------------- worlds ----------------

    def upsert_world(self, run_id: str, world_id: str, world_name: str, world_json: Dict[str, Any]) -> None:
        ts = _utc_ts()
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO worlds(run_id, world_id, world_name, world_json, created_at) VALUES(?,?,?,?,?)",
                (run_id, world_id, world_name, json.dumps(world_json, ensure_ascii=False), float(ts)),
            )

    def load_worlds(self, run_id: str) -> Dict[str, Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT world_id, world_json FROM worlds WHERE run_id=?", (run_id,))
        out: Dict[str, Dict[str, Any]] = {}
        for wid, wjson in cur.fetchall():
            out[wid] = json.loads(wjson)
        return out

    # ---------------- chunks ----------------

    def upsert_chunk(
        self,
        run_id: str,
        chunk_id: str,
        *,
        state: str,
        aabb_json: Dict[str, Any],
        metadata_json: Optional[Dict[str, Any]],
    ) -> None:
        ts = _utc_ts()
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO chunks(run_id, chunk_id, state, aabb_json, metadata_json, updated_at) VALUES(?,?,?,?,?,?)",
                (
                    run_id,
                    chunk_id,
                    state,
                    json.dumps(aabb_json, ensure_ascii=False),
                    json.dumps(metadata_json, ensure_ascii=False) if metadata_json is not None else None,
                    float(ts),
                ),
            )

    def load_chunks(self, run_id: str) -> Dict[str, Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT chunk_id, state, aabb_json, metadata_json FROM chunks WHERE run_id=?", (run_id,))
        out: Dict[str, Dict[str, Any]] = {}
        for cid, state, aabb_json, meta_json in cur.fetchall():
            out[cid] = {
                "chunk_id": cid,
                "state": state,
                "aabb": json.loads(aabb_json),
                "metadata": json.loads(meta_json) if meta_json else None,
            }
        return out

    # ---------------- agents ----------------

    def upsert_agent(self, run_id: str, agent_id: str, chunk_id: str, agent_json: Dict[str, Any]) -> None:
        ts = _utc_ts()
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO agents(run_id, agent_id, chunk_id, agent_json, updated_at) VALUES(?,?,?,?,?)",
                (run_id, agent_id, chunk_id, json.dumps(agent_json, ensure_ascii=False), float(ts)),
            )

    def delete_agent(self, run_id: str, agent_id: str) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM agents WHERE run_id=? AND agent_id=?", (run_id, agent_id))

    def load_agents(self, run_id: str) -> Dict[str, Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT agent_id, agent_json FROM agents WHERE run_id=?", (run_id,))
        out: Dict[str, Dict[str, Any]] = {}
        for aid, ajson in cur.fetchall():
            out[aid] = json.loads(ajson)
        return out

    # ---------------- events ----------------

    def append_event(self, run_id: str, t: float, type_: str, data: Dict[str, Any]) -> int:
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO events(run_id, t, type, data_json) VALUES(?,?,?,?)",
                (run_id, float(t), str(type_), json.dumps(data, ensure_ascii=False)),
            )
            return int(cur.lastrowid)

    def read_events(self, run_id: str, *, after_id: int = 0, limit: int = 1000) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT id, t, type, data_json FROM events WHERE run_id=? AND id>? ORDER BY id ASC LIMIT ?",
            (run_id, int(after_id), int(limit)),
        )
        out: List[Dict[str, Any]] = []
        for eid, t, typ, dj in cur.fetchall():
            out.append({"id": int(eid), "t": float(t), "type": typ, "data": json.loads(dj)})
        return out

    def latest_event_id(self, run_id: str) -> int:
        cur = self.conn.cursor()
        cur.execute("SELECT COALESCE(MAX(id), 0) FROM events WHERE run_id=?", (run_id,))
        row = cur.fetchone()
        return int(row[0]) if row else 0

    # ---------------- command trace ----------------

    def append_command(self, run_id: str, seq: int, t: float, cmd: str, args: Dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO command_trace(run_id, seq, t, cmd, args_json) VALUES(?,?,?,?,?)",
                (run_id, int(seq), float(t), str(cmd), json.dumps(args, ensure_ascii=False)),
            )

    def read_commands(self, run_id: str) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT seq, t, cmd, args_json FROM command_trace WHERE run_id=? ORDER BY seq ASC",
            (run_id,),
        )
        out: List[Dict[str, Any]] = []
        for seq, t, cmd, aj in cur.fetchall():
            out.append({"seq": int(seq), "t": float(t), "cmd": cmd, "args": json.loads(aj)})
        return out

# ---------------- proof chain state ----------------

def read_proof_state(self, run_id: str) -> Dict[str, Dict[str, Any]]:
    """Return {stream_type: {last_seq, last_hash, updated_at}}"""
    cur = self.conn.cursor()
    cur.execute(
        "SELECT stream_type, last_seq, last_hash, updated_at FROM proof_state WHERE run_id=?",
        (run_id,),
    )
    out: Dict[str, Dict[str, Any]] = {}
    for stream_type, last_seq, last_hash, updated_at in cur.fetchall():
        out[str(stream_type)] = {
            "last_seq": int(last_seq),
            "last_hash": str(last_hash),
            "updated_at": float(updated_at),
        }
    return out

def upsert_proof_state(self, run_id: str, stream_type: str, last_seq: int, last_hash: str) -> None:
    with self.conn:
        self.conn.execute(
            "INSERT INTO proof_state(run_id, stream_type, last_seq, last_hash, updated_at) VALUES(?,?,?,?,?) "
            "ON CONFLICT(run_id, stream_type) DO UPDATE SET last_seq=excluded.last_seq, last_hash=excluded.last_hash, updated_at=excluded.updated_at",
            (run_id, stream_type, int(last_seq), str(last_hash), _utc_ts()),
        )

