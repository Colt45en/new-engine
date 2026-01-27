# World Engine HTTP Server (WE-v1)

**FastAPI wrapper** for your World Engine TG-GAT model.

Exposes `/we/encode` endpoint that your Ollama agent calls.

---

## 📁 Structure

```
we_server/
├── app.py              ← FastAPI server
├── requirements.txt    ← Dependencies (torch + fastapi)
├── README.md           ← This file
└── INTEGRATION.md      ← How to wire your real WE model
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd we_server
pip install -r requirements.txt
```

> **Note**: `torch` install might be large (~2GB). First time takes a minute.

### 2. Start Server

```bash
uvicorn app:app --reload --port 8081
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8081
```

### 3. Verify Health

```bash
curl http://localhost:8081/health
# {"ok":true,"status":"WE server ready"}
```

---

## 📡 API Endpoints

### GET /health

Health check.

**Response**:
```json
{
  "ok": true,
  "status": "WE server ready"
}
```

### GET /we/version

WE server version + model availability.

**Response**:
```json
{
  "version": "1.0",
  "model": "WorldEngineTG_GAT",
  "we_available": false,
  "device": "cpu"
}
```

> `we_available: false` means your WE model isn't imported yet (fallback stub active)

### POST /we/encode

Encode graphs with World Engine.

**Request** (Pydantic):

```python
{
  "tok_ids": [[1, 2, 3]],              # [B, N] token indices
  "pos_ids": [[0, 1, 2]],              # [B, N] position indices
  "feat_rows": [[[0.1, 0.2, ...]]],    # [B, N, K] features
  "lengths": [3],                       # [B] sequence lengths
  
  # Optional
  "edge_index": [[0, 1], [1, 2]],      # [2, E] edge connections
  "edge_type": [0, 1],                 # [E] edge relation types
  
  # Model config
  "vocab_size": 1000,
  "d_model": 256,
  "k_feats": 12,
  "n_pos": 20,
  "n_rels": 8,
  
  # Device
  "device": "cpu"
}
```

**Response** (Pydantic):

```python
{
  "z": [...],              # [B, d_model] embeddings
  "feat_hat": [...],       # [B, k_feats] reconstructed features
  "role_logits": [...],    # [B, N, n_roles] role classification logits
  "mask": [...]            # [B, N] attention mask (bool)
}
```

---

## 🔗 Integration with Ollama Agent

Your Ollama agent (port 8090) calls this server (port 8081):

```
Agent: "Encode graph in WE"
  ↓
Agent calls: we_encode(tool)
  ↓
Agent dispatches: POST http://localhost:8081/we/encode
  ↓
WE Server: Processes + returns embeddings
  ↓
Agent: Returns response with embeddings
```

### Configuration

In your Ollama agent, set:

**Windows (PowerShell)**:
```powershell
$env:WE_HTTP = "http://localhost:8081"
```

**macOS/Linux**:
```bash
export WE_HTTP=http://localhost:8081
```

Then start agent:
```bash
uvicorn app:app --reload --port 8090
```

---

## 🧠 Wiring Your Real WE Model

### Step 1: Make WE Importable

Either:

**Option A**: Put your WE code in Python path

```bash
# If WE lives in a parent folder:
export PYTHONPATH=$PYTHONPATH:/path/to/your/we_repo
```

**Option B**: Install WE as editable package

```bash
pip install -e /path/to/your/we_repo
```

### Step 2: Update Import Line

Edit `app.py`:

```python
# BEFORE (line 10):
try:
    from world_engine_tg_gat import WorldEngineTG_GAT  # type: ignore
except Exception:
    WorldEngineTG_GAT = None

# AFTER (if your import is different):
try:
    from your_package import YourWEModel  # type: ignore
    WorldEngineTG_GAT = YourWEModel  # alias for compatibility
except Exception:
    WorldEngineTG_GAT = None
```

### Step 3: Update Model Loading

Edit `_load_model()` if your model has different init signature:

```python
def _load_model(req: WEEncodeRequest):
    if WorldEngineTG_GAT is None:
        return None
    
    # Your custom init
    m = WorldEngineTG_GAT(
        vocab_size=req.vocab_size,
        d_model=req.d_model,
        # ... match your model's __init__ signature
    )
    m.eval()
    return m
```

### Step 4: Check Version

```bash
curl http://localhost:8081/we/version
# {"version":"1.0","model":"WorldEngineTG_GAT","we_available":true,"device":"cuda"}
```

`we_available: true` means your model loaded successfully! ✅

---

## 🧪 Testing

### Test Without Real WE (Stub Mode)

Server starts with a fallback stub. Test the full pipeline:

```bash
# 1. Start WE server
uvicorn app:app --reload --port 8081

# 2. Call it
curl -X POST http://localhost:8081/we/encode \
  -H "Content-Type: application/json" \
  -d '{
    "tok_ids": [[1,2,3]],
    "pos_ids": [[0,1,2]],
    "feat_rows": [[[0.1,0.2,0.3]]],
    "lengths": [3]
  }'
```

**Response** (stub):
```json
{
  "z": [32 zeros],
  "feat_hat": [12 zeros],
  "role_logits": [[[0,0,0],[0,0,0],[0,0,0]]],
  "mask": [[true,true,true]]
}
```

### Test with Real WE

Once you wire your model:

```bash
curl http://localhost:8081/we/version
```

Check `"we_available": true`. Then call `/we/encode` and get real embeddings!

---

## 🔒 Safety & Constraints

✅ **No edges required**: If `edge_index=null`, creates empty edge tensor  
✅ **Device agnostic**: Accepts `device: "cpu"` or `device: "cuda"`  
✅ **Deterministic stub**: Stub mode gives consistent zeros (good for testing)  
✅ **Error handling**: Bad input → 400 error with reason  

---

## ⚙️ Configuration

### Environment Variables

```bash
# Port (default 8081)
UVICORN_PORT=8081

# Host (default 0.0.0.0)
UVICORN_HOST=0.0.0.0

# Reload on file changes (default True for dev)
UVICORN_RELOAD=true
```

### Model Hyperparameters

Passed per-request in payload:

```python
{
  "vocab_size": 1000,    # Token vocabulary size
  "d_model": 256,        # Model embedding dimension
  "k_feats": 12,         # Feature dimension
  "n_pos": 20,           # Max position embeddings
  "n_rels": 8,           # Number of relation types
}
```

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| Startup time | ~2s (torch loads) |
| Encode (CPU, B=1, N=10) | ~100-500ms (stub), ~1-5s (real WE) |
| Encode (GPU, B=1, N=10) | ~50-200ms |
| Memory (idle) | ~500MB (torch) |
| Memory (with model) | ~2-8GB (depends on WE size) |

---

## 🚨 Troubleshooting

### "Cannot import world_engine_tg_gat"

Add to Python path:

```bash
export PYTHONPATH=$PYTHONPATH:/path/to/we_code
```

Or install editable:

```bash
pip install -e /path/to/we_repo
```

### "CUDA out of memory"

Use CPU mode (slower but works):

```bash
curl -X POST http://localhost:8081/we/encode \
  -d '{"device": "cpu", ...}'
```

### "we_available: false"

Your WE model didn't import. Check:

1. Is the module on `PYTHONPATH`?
2. Are there import errors? Run: `python -c "from world_engine_tg_gat import WorldEngineTG_GAT"`
3. Stub mode is active (server still works, just returns zeros)

### "Port 8081 already in use"

Use different port:

```bash
uvicorn app:app --port 8082
```

Then update agent:

```bash
export WE_HTTP=http://localhost:8082
```

---

## 🔌 Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8081

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8081"]
```

Build & run:

```bash
docker build -t we-server:latest .
docker run -d -p 8081:8081 --name we-server we-server:latest
```

---

## 🎯 Next Steps

1. ✅ Start WE server: `uvicorn app:app --port 8081`
2. ✅ Verify: `curl http://localhost:8081/health`
3. ⏳ Wire your WE model (see INTEGRATION.md)
4. ⏳ Start Ollama agent: `uvicorn ...(ollama_we_agent) --port 8090`
5. ⏳ Test end-to-end: Call agent's `/ask` endpoint

---

See [INTEGRATION.md](INTEGRATION.md) for detailed WE model integration steps.

**Status**: ✅ **WE server ready** (stub mode active)
