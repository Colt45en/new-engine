# Configuration Reference

All configurable parameters for WE server and integration with agent.

---

## 🔧 Server Configuration

### Uvicorn (HTTP Server)

Set via environment variables or command line:

```bash
# Environment variables
export UVICORN_HOST=0.0.0.0
export UVICORN_PORT=8081
export UVICORN_RELOAD=true
export UVICORN_LOG_LEVEL=info

# Or command line
uvicorn app:app \
  --host 0.0.0.0 \
  --port 8081 \
  --reload \
  --log-level info
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `UVICORN_HOST` | `0.0.0.0` | Listen address (0.0.0.0 = all interfaces) |
| `UVICORN_PORT` | `8081` | Listen port |
| `UVICORN_RELOAD` | `false` | Auto-reload on file change (dev only) |
| `UVICORN_LOG_LEVEL` | `info` | Logging level (debug, info, warning) |
| `UVICORN_WORKERS` | `1` | Number of workers (production: cpu count) |

### PyTorch Configuration

```bash
# Use GPU
export CUDA_VISIBLE_DEVICES=0

# CPU only (no GPU)
export CUDA_VISIBLE_DEVICES=""

# Thread count (for CPU inference)
export TORCH_NUM_THREADS=4
```

---

## 📊 Request Configuration

All parameters passed in POST `/we/encode` request:

### Required Parameters

```json
{
  "tok_ids": [[1, 2, 3]],              // [B, N]
  "pos_ids": [[0, 1, 2]],              // [B, N]
  "feat_rows": [[[0.1, 0.2, ...]]],    // [B, N, K]
  "lengths": [3],                      // [B]
  "vocab_size": 1000,
  "d_model": 256,
  "k_feats": 12,
  "n_pos": 20,
  "n_rels": 8,
  "device": "cpu"
}
```

### Optional Parameters

```json
{
  "edge_index": [[0, 1], [1, 2]],      // [2, E] or null
  "edge_type": [0, 1]                  // [E] or null
}
```

### Model Hyperparameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `vocab_size` | 1000 | 100-100k | Token vocabulary size |
| `d_model` | 256 | 64-2048 | Model embedding dimension |
| `k_feats` | 12 | 1-128 | Feature reconstruction dimension |
| `n_pos` | 20 | 5-512 | Max position embeddings |
| `n_rels` | 8 | 1-64 | Number of relation types |

### Device Configuration

```json
{
  "device": "cpu"    // Use CPU (always available)
}
```

or

```json
{
  "device": "cuda"   // Use GPU (if available)
}
```

---

## 🔗 Integration Configuration (Agent)

### Environment Variables (ollama_we_agent)

```bash
# WE Server HTTP endpoint
export WE_HTTP=http://localhost:8081

# Ollama base URL
export OLLAMA_BASE=http://localhost:11434

# Ollama model name
export OLLAMA_MODEL=qwen2.5-coder

# Knowledge base directory
export KB_DIR=./kb

# Terminal working directory
export TERM_CWD=.

# Terminal allowlist (optional, default built-in)
export TERM_ALLOWLIST=python,pip,node,npm
```

### Docker Configuration

**docker-compose.yml**:

```yaml
agent:
  environment:
    - WE_HTTP=http://we_server:8081        # Service name (not localhost)
    - OLLAMA_BASE=http://ollama:11434
    - OLLAMA_MODEL=qwen2.5-coder
    - KB_DIR=./kb
    - TERM_CWD=/app
```

### Kubernetes Configuration

**k8s/agent-configmap.yaml**:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: agent-config
  namespace: world-engine
data:
  WE_HTTP: "http://we-server:8081"
  OLLAMA_BASE: "http://ollama:11434"
  OLLAMA_MODEL: "qwen2.5-coder"
  KB_DIR: "./kb"
  TERM_CWD: "."
```

---

## 📋 Model Configuration

### WorldEngineTG_GAT Initialization

If you're wiring a real model, check its `__init__` signature:

**Example (Stub)**:
```python
def _load_model(req: WEEncodeRequest):
    m = WorldEngineTG_GAT(
        vocab_size=req.vocab_size,
        d_model=req.d_model,
        k_feats=req.k_feats,
        n_pos=req.n_pos,
        n_rels=req.n_rels,
    )
    return m
```

**If your model uses different parameter names**:
```python
def _load_model(req: WEEncodeRequest):
    m = WorldEngineTG_GAT(
        vocab_size=req.vocab_size,
        hidden_dim=req.d_model,        # Note: different name
        feature_dim=req.k_feats,
        max_pos=req.n_pos,
        num_relations=req.n_rels,
    )
    return m
```

Edit `app.py` to match your model's signature.

---

## 🔐 Security Configuration

### Allowed Hosts (CORS)

Add to `app.py` if deploying to production:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",      # React frontend
        "http://localhost:8090",      # Agent server
        "https://api.worldengine.io"  # Production domain
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Rate Limiting

Add to requirements.txt:
```
slowapi
```

Add to `app.py`:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/we/encode")
@limiter.limit("10/minute")
def we_encode(req: WEEncodeRequest):
    ...
```

### Timeout Configuration

Edit timeout in `tools_we.py` (agent side):

```python
# Default: 30 seconds
resp = requests.post(
    f"{WE_HTTP}/we/encode",
    json=payload,
    timeout=30  # Change this value
)
```

---

## 📈 Performance Tuning

### Batch Processing

Send multiple graphs at once:

```json
{
  "tok_ids": [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
  ],
  "pos_ids": [...],
  "feat_rows": [...],
  "lengths": [3, 3, 3],  // One per batch item
  ...
}
```

Returns batch-sized outputs: `z` shape becomes `[3, d_model]`.

### Cache Control

No built-in caching (client-side can cache):

```python
# Example: Cache on agent side
import hashlib
import json

def get_we_encoding(payload):
    key = hashlib.md5(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    
    if key in cache:
        return cache[key]
    
    result = requests.post(f"{WE_HTTP}/we/encode", json=payload).json()
    cache[key] = result
    return result
```

---

## 🚀 Production Deployment Configuration

### Gunicorn (WSGI Server)

Better than Uvicorn for production:

```bash
pip install gunicorn

gunicorn app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8081 \
  --access-logfile - \
  --error-logfile -
```

### Nginx Reverse Proxy

```nginx
upstream we_server {
    server 127.0.0.1:8081;
}

server {
    listen 443 ssl http2;
    server_name api.worldengine.io;
    
    ssl_certificate /etc/letsencrypt/live/worldengine.io/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/worldengine.io/privkey.pem;
    
    location / {
        proxy_pass http://we_server;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

---

## 📊 Monitoring Configuration

### Prometheus Metrics

Add to `app.py`:

```python
from prometheus_client import Counter, Histogram, generate_latest

we_requests = Counter('we_requests_total', 'Total WE encode requests')
we_duration = Histogram('we_duration_seconds', 'WE encode duration')

@app.post("/we/encode")
def we_encode(req: WEEncodeRequest):
    with we_duration.time():
        we_requests.inc()
        # ... implementation
```

Expose metrics:
```python
@app.get("/metrics")
def metrics():
    return generate_latest()
```

### Logging Configuration

```python
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('we_server.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)
```

---

## ✅ Configuration Checklist

- [ ] `UVICORN_PORT=8081` matches agent's `WE_HTTP` port
- [ ] `CUDA_VISIBLE_DEVICES` set correctly for your GPU
- [ ] `WE_HTTP` in agent points to WE server address
- [ ] `OLLAMA_BASE` in agent points to Ollama address
- [ ] `KB_DIR` exists and contains documentation files
- [ ] CORS allowed for frontend/agent if cross-origin
- [ ] Rate limiting configured for production
- [ ] Logging configured for debugging
- [ ] Health checks passing

---

## 🔗 Related Files

- [QUICKREF.md](./QUICKREF.md) — API quick reference
- [INTEGRATION.md](./INTEGRATION.md) — How to wire your WE model
- [SETUP.md](./SETUP.md) — Full setup instructions
- [DEPLOYMENT.md](./DEPLOYMENT.md) — Production deployment

---

**Ready to configure!** Start with environment variables, then tune as needed. 🚀
