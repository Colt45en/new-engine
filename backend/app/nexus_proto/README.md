# Nexus Prototype (CLI + Logs + FastAPI) — Upgraded

You now have:

✅ **SQLite persistence** (worlds / chunks / agents / ordered events / command trace)  
✅ **True streaming event bus** via **SSE** (`/events`)  
✅ **Policy registry** (action-specific checks, keeper-gated `spawn_world`)  
✅ **Replayable runs** (deterministic command trace)  

Everything is deterministic under `--seed` (except wall-clock timestamps).

---

## Install

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r nexus_proto/requirements.txt
```

---

## CLI — Persistence + Replay

### Use SQLite persistence

```bash
python -m nexus_proto.cli --store ./nexus.db status
```

That creates a new `run_id` automatically and persists state as you operate.

### List runs

```bash
python -m nexus_proto.cli --store ./nexus.db runs
```

### Load a specific run

```bash
python -m nexus_proto.cli --store ./nexus.db --run <RUN_ID> status
```

### Drive streaming + spawn agents

```bash
python -m nexus_proto.cli --store ./nexus.db observer 0 0 0
python -m nexus_proto.cli --store ./nexus.db step --n 10
python -m nexus_proto.cli --store ./nexus.db agents
```

### Spawn world (policy + keeper-gated)

```bash
python -m nexus_proto.cli --store ./nexus.db spawn-world Eden_01
```

If it returns `ok: false`, run more steps until thresholds clear:

```bash
python -m nexus_proto.cli --store ./nexus.db step --n 20
```

### Export command trace

```bash
python -m nexus_proto.cli --store ./nexus.db trace --out ./trace.json
```

### Replay a stored run into a new snapshot (deterministic)

```bash
python -m nexus_proto.cli --store ./nexus.db replay --run <RUN_ID> --out ./replayed_snapshot.json
```

You can optionally override seed:

```bash
python -m nexus_proto.cli --store ./nexus.db replay --run <RUN_ID> --out ./replayed_snapshot.json --seed 777
```

---

## FastAPI — Persistence + SSE Events

Start the server with persistence:

```bash
python nexus_proto/run_server.py --host 127.0.0.1 --port 8000 --seed 12345 --store ./nexus.db --log ./nexus.jsonl
```

### Key endpoints

- `GET  /status`
- `POST /observer`  `{ "x": 0, "y": 0, "z": 0 }`
- `POST /step`      `{ "n": 10 }`
- `POST /worlds/spawn` `{ "name": "Eden_01", "regions": 5, "chars": 15 }`
- `GET  /chunks`
- `GET  /agents?chunk_id=C_0_0`
- `GET  /runs` (requires `--store`)
- `GET  /runs/{run_id}/trace` (requires `--store`)

### SSE event stream

Open in a browser or curl:

```bash
curl -N http://127.0.0.1:8000/events
```

Resume from an event id:

```bash
curl -N "http://127.0.0.1:8000/events?last_id=150"
```

---

## What to upgrade next (best next move)

1) Add **WebSockets** (bi-directional control + streaming)  
2) Add **SQLite → domain schema** (typed tables instead of JSON blobs)  
3) Add **replay verification** (hash snapshots per tick to detect drift)  
4) Add **policy bundles** (risk-tier checks per action)



## Gateway ingestion (GWP v1) + Observation Operator ✅

The server now accepts external streamed events (NovaOmega, physics, etc.) via:

- `POST /api/gateway` (alias: `POST /gateway`)

Payload formats:

**Single event**
```json
{
  "stream_type": "novaomega",
  "event_type": "physics.step",
  "ts": 1735160000,
  "payload": {"collision_count": 3},
  "proof": { "seq": 1, "prev_hash": "", "hash": "<sha256>" }
}
```

**Batch**
```json
{
  "batch": [ { "...": "..." }, { "...": "..." } ],
  "sent_ts": 1735160001
}
```

Server guarantees:
- proof-hash verification (sha256 of canonical JSON with sorted keys)
- per-`stream_type` ordering via `(seq, prev_hash)` chain
- accepted events are persisted + streamed over SSE (`GET /events`)
- observation tiers are computed for each accepted gateway event and logged as `obs.tier`

This is aligned with the “Observation Operator Hook” and `/api/gateway` contract described in your spec. 


---

## Advanced World API (NovaSynapse + ThermodynamicSymbolicEngine)

Create a world (keeps existing contracts; adds bundle):

```bash
curl -s -X POST http://127.0.0.1:8000/api/worlds/create \
  -H "Content-Type: application/json" \
  -d '{"name":"Mystic Realms","regions":5,"chars":15,"center_chunk":"C_0_0"}' | python -m json.tool
```

List / fetch:

- `GET /api/worlds`
- `GET /api/worlds/{world_id}`

Backward compatible:

- `POST /worlds/spawn` unchanged; now includes extra `world.bundle`.
