# WE Server Quick Reference Index

Fast lookup for common tasks and API details.

---

## 🎯 Quick Start (60 Seconds)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Start
uvicorn app:app --reload --port 8081

# 3. Verify
curl http://localhost:8081/health
# {"ok":true,"status":"WE server ready"}

# 4. Done! ✅
```

---

## 📡 API Quick Reference

### Health Check

```bash
curl http://localhost:8081/health
```

**Response**: `{"ok": true, "status": "WE server ready"}`

---

### Get Version + Model Info

```bash
curl http://localhost:8081/we/version
```

**Response**:
```json
{
  "version": "1.0",
  "model": "WorldEngineTG_GAT",
  "we_available": false,
  "device": "cpu"
}
```

Key field: `we_available: true` = Real WE model loaded ✅

---

### Encode Graph (Main Endpoint)

```bash
curl -X POST http://localhost:8081/we/encode \
  -H "Content-Type: application/json" \
  -d '{
    "tok_ids": [[1, 2, 3]],
    "pos_ids": [[0, 1, 2]],
    "feat_rows": [[[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]]],
    "lengths": [3],
    "vocab_size": 1000,
    "d_model": 256,
    "k_feats": 12,
    "n_pos": 20,
    "n_rels": 8,
    "device": "cpu"
  }'
```

**Response** (stub mode):
```json
{
  "z": [32 zeros],
  "feat_hat": [12 zeros],
  "role_logits": [3x3 zeros],
  "mask": [[true, true, true]]
}
```

**Response** (real WE mode):
```json
{
  "z": [[-0.123, 0.456, ...]],
  "feat_hat": [[0.1, 0.2, ...]],
  "role_logits": [[[0.1, 0.2, 0.3], [...], [...]]],
  "mask": [[true, true, true]]
}
```

---

## 🔧 Configuration

### Environment Variables

```bash
export UVICORN_HOST=0.0.0.0     # Listen address
export UVICORN_PORT=8081        # Port
export UVICORN_RELOAD=true      # Auto-reload on file change
```

### Request Parameters

**WEEncodeRequest** (Pydantic model):

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `tok_ids` | `list[list[int]]` | ✅ | Token indices, shape [B, N] |
| `pos_ids` | `list[list[int]]` | ✅ | Position indices, shape [B, N] |
| `feat_rows` | `list[list[list[float]]]` | ✅ | Features, shape [B, N, K] |
| `lengths` | `list[int]` | ✅ | Sequence lengths, shape [B] |
| `edge_index` | `list[list[int]]` \| null | ❌ | Edge connections, shape [2, E] |
| `edge_type` | `list[int]]` \| null | ❌ | Edge types, shape [E] |
| `vocab_size` | `int` | ✅ | Token vocabulary size |
| `d_model` | `int` | ✅ | Model embedding dimension |
| `k_feats` | `int` | ✅ | Feature dimension |
| `n_pos` | `int` | ✅ | Max position embeddings |
| `n_rels` | `int` | ✅ | Number of relation types |
| `device` | `str` | ✅ | `"cpu"` or `"cuda"` |

**Example with edges**:
```json
{
  "tok_ids": [[1, 2, 3]],
  "pos_ids": [[0, 1, 2]],
  "feat_rows": [...],
  "lengths": [3],
  "edge_index": [[0, 1, 1], [1, 0, 2]],  // 3 edges: 0→1, 1→0, 1→2
  "edge_type": [0, 0, 1],                // Types: both 0, one 1
  "vocab_size": 1000,
  "d_model": 256,
  "k_feats": 12,
  "n_pos": 20,
  "n_rels": 8,
  "device": "cpu"
}
```

---

## 🧠 Integration Points

### From Ollama Agent

Agent calls WE server from `tools_we.py`:

```python
# ollama_we_agent/tools_we.py

import requests

WE_HTTP = os.getenv("WE_HTTP", "http://localhost:8081")

def encode(payload: dict) -> dict:
    resp = requests.post(
        f"{WE_HTTP}/we/encode",
        json=payload,
        timeout=30
    )
    return resp.json()
```

**Configuration**:
```bash
export WE_HTTP=http://localhost:8081
```

---

## 🚨 Error Codes

| Code | Reason | Fix |
|------|--------|-----|
| 200 | Success | ✅ |
| 400 | Bad input (Pydantic validation) | Check request JSON matches schema |
| 422 | Validation error (missing field) | Ensure all required fields present |
| 500 | Server error | Check logs, restart |
| Connection refused | WE server not running | `uvicorn app:app --port 8081` |

---

## 🐛 Debugging Tips

### Enable Verbose Logging

```python
# In app.py, add:
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check If Model Loads

```python
python -c "from world_engine_tg_gat import WorldEngineTG_GAT; print('✅ Loaded')"
```

### Test With Python

```python
import requests

resp = requests.post(
    "http://localhost:8081/we/encode",
    json={
        "tok_ids": [[1, 2, 3]],
        "pos_ids": [[0, 1, 2]],
        "feat_rows": [[[0.1] * 12] * 3],
        "lengths": [3],
        "vocab_size": 1000,
        "d_model": 256,
        "k_feats": 12,
        "n_pos": 20,
        "n_rels": 8,
        "device": "cpu"
    }
)
print(resp.json())
```

---

## 📊 Performance Tips

| Issue | Solution |
|-------|----------|
| Slow encoding (CPU) | Use GPU: `"device": "cuda"` |
| Out of memory | Reduce batch size: `len(tok_ids)` = 1 |
| Slow LLM startup | Keep Ollama running in background |
| Port already in use | Use different port: `--port 8082` |

---

## 🔗 File Locations

```
we_server/
├── app.py                    ← Main FastAPI server
├── requirements.txt          ← Dependencies
├── README.md                 ← Full documentation
├── INTEGRATION.md            ← How to wire your WE model
├── SETUP.md                  ← End-to-end setup
├── ARCHITECTURE.md           ← System design
├── DEPLOYMENT.md             ← Production deployment
└── QUICKREF.md               ← This file
```

---

## ✅ Checklist: Is WE Server Ready?

- [ ] `pip install -r requirements.txt` ran successfully
- [ ] `uvicorn app:app --port 8081` starts without errors
- [ ] `curl http://localhost:8081/health` returns 200
- [ ] `curl http://localhost:8081/we/version` shows `we_available: false` (or `true` if model loaded)
- [ ] Can POST to `/we/encode` with sample data
- [ ] Agent (port 8090) can reach WE server (port 8081)

---

## 🎯 Next Steps

1. **Wire Real WE Model** → See [INTEGRATION.md](./INTEGRATION.md)
2. **Start All Servers** → See [SETUP.md](./SETUP.md)
3. **Add Docs to Agent** → Copy *.md files to `ollama_we_agent/kb/`
4. **Test Agent** → `curl -X POST http://localhost:8090/ask -d '{"message":"..."}'`
5. **Deploy** → See [DEPLOYMENT.md](./DEPLOYMENT.md)

---

## 🔗 Related Files

- [Agent docs](../ollama_we_agent/README.md)
- [Full Architecture](./ARCHITECTURE.md)
- [Setup guide](./SETUP.md)

---

**Status**: ✅ **WE server scaffolding complete!**

Questions? Check the relevant guide:
- How to run? → [SETUP.md](./SETUP.md)
- How to wire model? → [INTEGRATION.md](./INTEGRATION.md)
- How to deploy? → [DEPLOYMENT.md](./DEPLOYMENT.md)
- How does it work? → [ARCHITECTURE.md](./ARCHITECTURE.md)
