# World Engine Integration Guide

Two ways to wire your WE into the Ollama agent. Pick one!

---

## Option 1: HTTP Service (Recommended for MVP) 🌐

Agent calls WE via HTTP POST endpoint.

### Setup

**Step 1**: Create WE server (`we_server.py` in your WE project):

```python
# we_server.py
from fastapi import FastAPI
import numpy as np
from world_engine import encode as we_encode  # your WE module

app = FastAPI(title="World Engine HTTP Server")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/we/encode")
def we_encode_endpoint(payload: dict):
    """
    Expected payload structure (customize for your WE):
    {
        "nodes": [{"id": "n1", "label": "Hero", "type": "character"}, ...],
        "edges": [{"from": "n1", "to": "n2", "type": "fights"}, ...],
        "feat_rows": [...],  # optional
        "lengths": [...],    # optional
    }
    """
    try:
        # Your WE encoding
        z, narrative = we_encode(payload)
        
        return {
            "ok": True,
            "embeddings": z.tolist() if isinstance(z, np.ndarray) else z,
            "narrative": narrative,
            "payload_received": payload,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)
```

**Step 2**: Start WE server (separate terminal):

```bash
# In your WE project folder
python we_server.py
# Output: Uvicorn running on http://0.0.0.0:8081
```

**Step 3**: Agent is ready (already configured to call `http://localhost:8081/we/encode`)

```bash
# Agent server still running on 8090
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"Encode this graph: nodes=[Hero,Dragon] edges=[(Hero,fights,Dragon)]"}'
```

Agent will call WE and return:

```json
{
  "ok": true,
  "reply": "I encoded the graph with World Engine. The hero-dragon relationship embeddings...",
  "steps": 2
}
```

### Pros & Cons

✅ **Modular**: WE runs independently  
✅ **Scalable**: Can run WE on different machine  
✅ **Easy to test**: Call `/we/encode` directly  
❌ **Network overhead**: HTTP latency (~10-50ms)  

### Custom Payload Format

If your WE expects different structure, edit `tools_we.py`:

```python
# tools_we.py
def encode(self, payload: Dict[str, Any]) -> Dict[str, Any]:
    # payload is whatever agent passes
    # e.g., {"prompt": "...narrative..."} or {"tensor": [...]}
    url = f"{self.we_http_base}/we/encode"
    r = requests.post(url, json=payload, timeout=30)
    r.raise_for_status()
    return r.json()
```

---

## Option 2: Direct Import (Simple) 🐍

Import WE directly into agent process.

### Setup

**Step 1**: Make WE importable

Ensure your WE is installed or in PYTHONPATH:

```bash
# Option A: pip install
pip install world-engine  # if published

# Option B: Add to path
export PYTHONPATH=$PYTHONPATH:/path/to/world_engine
```

**Step 2**: Modify `tools_we.py`:

```python
# tools_we.py
from __future__ import annotations
from typing import Dict, Any

class WETwitter:
    def __init__(self, we_http_base: str = "http://localhost:8081", use_local: bool = False):
        self.we_http_base = we_http_base.rstrip("/")
        self.use_local = use_local
        
        if use_local:
            try:
                from world_engine import encode as we_encode
                self.we_encode_fn = we_encode
            except ImportError:
                raise ImportError("world_engine not found. Install or set PYTHONPATH.")

    def encode(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self.use_local:
            # Local import
            try:
                z, narrative = self.we_encode_fn(payload)
                return {
                    "ok": True,
                    "embeddings": z.tolist() if hasattr(z, 'tolist') else z,
                    "narrative": narrative,
                }
            except Exception as e:
                return {"ok": False, "error": str(e)}
        else:
            # HTTP mode
            import requests
            url = f"{self.we_http_base}/we/encode"
            r = requests.post(url, json=payload, timeout=30)
            r.raise_for_status()
            return r.json()
```

**Step 3**: Enable local mode via env:

```bash
export WE_LOCAL=1
uvicorn app:app --reload --port 8090
```

**Step 4**: Agent now calls WE directly (no HTTP):

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"Encode graph in WE..."}'
```

### Pros & Cons

✅ **Fast**: No HTTP overhead  
✅ **Simple**: One Python process  
✅ **Direct debugging**: Step through WE code  
❌ **Tight coupling**: WE and agent share dependencies  
❌ **Heavier process**: Both loaded in memory  

---

## Decision Tree

**Which to choose?**

```
Are you building the WE server separately?
├─ YES → Use Option 1 (HTTP Service) ✅
└─ NO:
    Is WE already Python + importable?
    ├─ YES → Use Option 2 (Direct Import) ✅
    └─ NO → Start with Option 1 (HTTP Service) ✅
```

**Recommended**: **Option 1** for cleanest architecture.

---

## Example: Agent → WE → Narrative Flow

### User Request

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Turn this into a World Engine narrative: Hero fights Dragon for treasure"
  }'
```

### Agent Loop

1. **Parse message**: "Turn this into..."
2. **Call LLM**: "I should build a graph and encode it"
3. **Extract graph**: nodes=[Hero, Dragon, Treasure], edges=[...]
4. **Call we_encode()**:
   - **Option 1**: `POST http://localhost:8081/we/encode { nodes, edges }`
   - **Option 2**: `from world_engine import encode; encode({...})`
5. **Get embeddings + narrative** back
6. **Format response**: "Based on the World Engine encoding..."

### Final Response

```json
{
  "ok": true,
  "reply": "I encoded the hero-dragon-treasure graph. The narrative flows as: Hero awakens (embedding [0.1, 0.2, ...]), encounters Dragon (embedding [0.3, 0.4, ...]), battles fiercely, claims the treasure (embedding [0.5, ...]). The overall narrative arc suggests a classic Hero's Journey pattern.",
  "steps": 5
}
```

---

## Testing WE Integration

### Test Option 1 (HTTP)

```bash
# Start WE server
python we_server.py  # listens on :8081

# Call directly
curl -X POST http://localhost:8081/we/encode \
  -H "Content-Type: application/json" \
  -d '{"nodes":[{"id":"n1","label":"Hero"}],"edges":[]}'
```

### Test Option 2 (Import)

```python
# test_we.py
import os
os.environ['WE_LOCAL'] = '1'

from tools_we import WETwitter

we = WETwitter(use_local=True)
result = we.encode({"nodes":[{"id":"n1","label":"Hero"}],"edges":[]})
print(result)
```

---

## Extending WE Integration

### Add More Tools

Example: `graph_extract_from_docs`

```python
# agent.py
def _tools_schema(self):
    return [
        ...existing tools...
        {
            "type": "function",
            "function": {
                "name": "graph_from_docs",
                "description": "Extract entities/relationships from docs and build WE graph",
                "parameters": {
                    "type": "object",
                    "required": ["query"],
                    "properties": {
                        "query": {"type": "string", "description": "What to extract from docs"}
                    }
                }
            }
        }
    ]

def _dispatch(self, tool_name, args):
    ...
    if tool_name == "graph_from_docs":
        query = args.get("query")
        # 1. Search docs
        hits = self.kb.search(query, topk=10)
        # 2. Extract entities
        entities = extract_entities_from_chunks([h["text"] for h in hits])
        # 3. Build graph
        graph = {"nodes": entities, "edges": []}
        # 4. Encode with WE
        result = self.we.encode(graph)
        return result
```

### Call from Agent

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"Extract characters from my docs and create a WE graph"}'
```

Agent will:
1. `docs_search("characters from my docs")`
2. Extract entities from results
3. `we_encode(graph)` with extracted entities
4. Return narrative

---

## Deployment

### Both Services in Docker Compose

```yaml
# docker-compose.yml
version: "3.9"

services:
  we_server:
    build:
      context: ./world_engine
      dockerfile: Dockerfile
    ports:
      - "8081:8081"
    networks:
      - we-net

  agent:
    build:
      context: ./ollama_we_agent
      dockerfile: Dockerfile
    ports:
      - "8090:8090"
    environment:
      WE_HTTP: http://we_server:8081
    depends_on:
      - we_server
    networks:
      - we-net

networks:
  we-net:
```

Deploy:

```bash
docker-compose up --build
```

---

**Ready?** Reply **"Option 1"** or **"Option 2"** and I'll create the matching WE server! 🚀

Or if you have your WE repo link, I can create both scaffolds together.
