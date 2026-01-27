# Architecture: Three-Tier Agent System

Complete technical documentation of the full-stack World Engine + Ollama Agent architecture.

---

## 🏗️ System Layers

```
┌─────────────────────────────────────────────────────────────┐
│                   USER INTERFACE                             │
│  (Browser, CLI, REST API)                                   │
└────────────────────┬────────────────────────────────────────┘
                     │
         HTTP POST /ask {"message": "..."}
                     │
┌────────────────────▼────────────────────────────────────────┐
│          TIER 1: AI AGENT SERVER (Port 8090)                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  ollama_we_agent/app.py                              │   │
│  │  • Receives /ask requests                            │   │
│  │  • Calls local Ollama LLM                            │   │
│  │  • Dispatches tool calls                             │   │
│  │  • Returns formatted responses                       │   │
│  └──────────────────────────────────────────────────────┘   │
│                  │           │           │                   │
│      ┌───────────┴───────────┴───────────┴────────┐          │
│      │   Function Calling (Tool Dispatch)         │          │
└──────┼────────────────────────────────────────────┼──────────┘
       │                                            │
       ▼                                            ▼
┌────────────────────┐           ┌──────────────────────────┐
│ Tier 2A: LocalKB   │           │ Tier 2B: Backends        │
│ ────────────────   │           │ ─────────────────────────│
│ • docs_search      │           │                          │
│   └─ TF-IDF        │           │ • we_encode              │
│   └─ kb/*.md       │           │   └─ HTTP POST :8081     │
│                    │           │                          │
│ Input: query str   │           │ • terminal_run           │
│ Output: [rank]     │           │   └─ subprocess          │
│         citations  │           │   └─ approval gate       │
└────────────────────┘           │                          │
                                 │ Input: args              │
                                 │ Output: stdout/stderr    │
                                 └──────┬────────────────────┘
                                        │
                            HTTP POST /we/encode
                                        │
                                        ▼
                    ┌───────────────────────────────────┐
                    │ TIER 3: WORLD ENGINE HTTP          │
                    │ ────────────────────────────────   │
                    │ we_server/app.py (:8081)           │
                    │                                   │
                    │ POST /we/encode                    │
                    │ ├─ tok_ids, pos_ids [B, N]        │
                    │ ├─ feat_rows [B, N, K]            │
                    │ ├─ edge_index [2, E], type [E]    │
                    │ └─ model config                   │
                    │                                   │
                    │ Returns:                          │
                    │ ├─ z [B, d_model] embeddings     │
                    │ ├─ feat_hat [B, k_feats]         │
                    │ ├─ role_logits [B, N, n_roles]  │
                    │ └─ mask [B, N] attention         │
                    └───────────────────────────────────┘
                                   │
                            (Fallback stub if model not loaded)
                                   │
                                   ▼
                    ┌───────────────────────────────────┐
                    │ OPTIONAL: Real WE Model            │
                    │ ─────────────────────────────────  │
                    │ world_engine_tg_gat/               │
                    │ • WorldEngineTG_GAT class          │
                    │ • forward() → {z, feat_hat, ...}  │
                    │                                   │
                    │ (If not available, server returns  │
                    │  deterministic zeros)              │
                    └───────────────────────────────────┘
```

---

## 📦 Three Codebases

### 1. **ollama_we_agent/** ⭐ PRIMARY

**Purpose**: AI Agent with tool calling (Ollama-based, FREE)

**What It Does**:
- User posts `/ask {"message": "..."}`
- Agent calls local Ollama LLM with tools schema
- LLM decides which tool to use (docs_search, we_encode, terminal_run)
- Agent dispatches tool, processes result
- Agent loops until answer is final (max 5 steps)
- Returns JSON response with answer + step metadata

**Key Files**:

```
ollama_we_agent/
├── app.py                    ← FastAPI server, /ask endpoint
├── agent.py                  ← Core agent loop
│   ├── _tools_schema()       ← 3 tools: docs_search, we_encode, terminal_run
│   ├── _dispatch()           ← Route tool_calls to correct handler
│   └── ask()                 ← Main LLM loop
├── tools_docs.py             ← LocalKB search
│   └── TF-IDF vectorizer
├── tools_terminal.py         ← Safe command execution
│   └── Approval gate + allowlist
├── tools_we.py               ← World Engine HTTP wrapper
│   └── POST http://localhost:8081/we/encode
├── kb/                       ← Documentation files (*.md/*.txt)
│   ├── README.md
│   ├── SETUP.md
│   └── ...
└── requirements.txt
```

**Environment**:
```bash
OLLAMA_BASE=http://localhost:11434  (Ollama service)
OLLAMA_MODEL=qwen2.5-coder          (Fast 7B model)
KB_DIR=./kb                         (Local docs)
TERM_CWD=.                          (Terminal working dir)
WE_HTTP=http://localhost:8081       (WE server)
```

**Ports**:
- `:8090` — Agent server (listens here)
- `:11434` → Ollama (calls here)
- `:8081` → WE Server (calls here via tools_we.py)

---

### 2. **we_server/** (NEW, Scaffolded)

**Purpose**: World Engine HTTP wrapper

**What It Does**:
- Exposes `/we/encode` POST endpoint
- Accepts graph data (nodes, edges, features)
- Loads WorldEngineTG_GAT model (or stub if not available)
- Runs forward pass
- Returns embeddings + reconstructed features + role logits

**Key Files**:

```
we_server/
├── app.py                    ← FastAPI server, /we/encode endpoint
│   ├── WEEncodeRequest       ← Pydantic input model
│   ├── WEEncodeResponse      ← Pydantic output model
│   ├── _ensure_edges()       ← Handle None/empty edges
│   ├── _load_model()         ← Import WorldEngineTG_GAT
│   └── POST /we/encode       ← Main endpoint with fallback stub
├── requirements.txt          ← torch, fastapi, uvicorn, pydantic
└── README.md, INTEGRATION.md, SETUP.md
```

**Endpoints**:
- `GET /health` → `{"ok": true, "status": "..."}`
- `GET /we/version` → `{"version": "1.0", "we_available": bool, "device": "cpu|cuda"}`
- `POST /we/encode` → Accepts graph, returns embeddings

**Fallback Behavior**:
- If `world_engine_tg_gat.WorldEngineTG_GAT` import fails
- Returns deterministic zero tensors (safe for testing)
- Real WE can be wired in later (see INTEGRATION.md)

**Port**: `:8081`

---

### 3. **we_agent_runtime/** (OpenAI Version, Archived)

**Purpose**: AI Agent with tool calling (OpenAI-based, PAID)

**Status**: Fully functional but cost is $10-50/month. **Replaced by Ollama version.**

**Key Difference from Ollama**:
- Uses `openai.ChatCompletion.create()` instead of `requests.post(http://localhost:11434/api/chat)`
- Requires OpenAI API key
- Everything else (tools, dispatch) identical

**When to Use**: Only if you want cloud-based ChatGPT instead of local LLM.

---

## 🔄 Request Flow (End-to-End)

### Example: User asks "Encode a graph with World Engine"

```
1. USER (Terminal)
   POST /ask {"message": "Encode graph: nodes=[A,B,C], edges=[A→B, B→C]"}
   │
   ├─→ Agent Server (:8090)
   │
   2. AGENT.ask()
      a) Load message
      b) Build system prompt + message + tools schema
      c) Call LLM: POST http://localhost:11434/api/chat
         {
           "model": "qwen2.5-coder",
           "messages": [...],
           "tools": [
             {"name": "docs_search", ...},
             {"name": "we_encode", ...},
             {"name": "terminal_run", ...}
           ]
         }
      │
      3. OLLAMA LLM
         Reasons: User wants WE encoding
         Response: tool_call{"name": "we_encode", "args": {...}}
         │
      4. AGENT._dispatch("we_encode", args)
         ├─→ tools_we.py.encode(args)
         │   ├─ Build WEEncodeRequest (tok_ids, pos_ids, feat_rows, ...)
         │   └─ POST http://localhost:8081/we/encode
         │      │
         5. WE SERVER (:8081)
            ├─ Load model (or stub)
            ├─ tok = torch.tensor(args["tok_ids"])
            ├─ Run: z, feat_hat, role_logits, mask = model(...)
            └─ Return: {"z": [...], "feat_hat": [...], ...}
            │
         │   ├─ Get response: {"z": [...], ...}
         │   └─ Return: {
         │       "ok": true,
         │       "z": [...],
         │       "feat_hat": [...]
         │     }
         │
      6. AGENT (back from tool)
         ├─ Format tool result as message
         ├─ Add to conversation history
         └─ Loop? Check if done
            ├─ If no more tools needed: return answer
            └─ If more tools needed: call LLM again
         │
   7. AGENT.ask() Returns:
      {
        "ok": true,
        "reply": "I encoded the graph using World Engine. The embedding z has shape (3, 256), feature reconstruction has shape (3, 12), and role logits shape (3, 3).",
        "steps": 1
      }

8. USER gets response
```

---

## 🛠️ Tool Implementations

### Tool 1: docs_search (LocalKB)

**Purpose**: Search local documentation

**Implementation**:
```python
# tools_docs.py

class LocalKB:
    def build(kb_dir="./kb"):
        # Load all *.md, *.txt from kb_dir
        # Chunk each doc (900 chars, 120 overlap)
        # Compute TF-IDF vectors (no external NLP lib)
        # Store chunk texts + vectors
        
    def search(query, topk=5):
        # Tokenize query (regex-based)
        # Compute TF-IDF vector for query
        # Cosine similarity against all chunks
        # Return top-k with stable citations [rank] doc#chunk
```

**Called By**: Agent (LLM decides to call docs_search)

**Input**: `{"query": "What is World Engine?"}`

**Output**: 
```json
{
  "results": [
    {"rank": 1, "text": "World Engine is...", "citation": "[1] README.md#chunk0"},
    ...
  ]
}
```

**No External Calls**: Everything local (KB files on disk)

---

### Tool 2: we_encode (World Engine)

**Purpose**: Encode graphs with World Engine

**Implementation**:
```python
# tools_we.py

def encode(payload):
    # Payload has: tok_ids, pos_ids, feat_rows, lengths, edges, model config
    # Build WEEncodeRequest
    # POST http://localhost:8081/we/encode
    # Get WEEncodeResponse
    # Return: {"ok": true, "z": [...], ...}
```

**Called By**: Agent (LLM decides to encode)

**Input**: 
```json
{
  "tok_ids": [[1, 2, 3]],
  "pos_ids": [[0, 1, 2]],
  "feat_rows": [[[0.1, 0.2, ...]]],
  "lengths": [3],
  "edge_index": [[0, 1], [1, 2]],
  "edge_type": [0, 1]
}
```

**Output**:
```json
{
  "ok": true,
  "z": [[-0.123, 0.456, ...]],
  "feat_hat": [[0.1, 0.2, ...]],
  "role_logits": [...],
  "mask": [[true, true, true]]
}
```

**Calls**: WE Server (:8081)

---

### Tool 3: terminal_run (Safe Execution)

**Purpose**: Run terminal commands safely

**Implementation**:
```python
# tools_terminal.py

ALLOWLIST = ["python", "python3", "pip", "node", "npm", "git", "ls", "dir", ...]

def run(command, approved=False):
    if not approved:
        return {"error": "approval_required"}
    
    # Parse command (no shell=True to prevent injection)
    # Check executable against allowlist
    # subprocess.run(command, timeout=30s)
    # Return stdout + stderr (capped at 8KB)
```

**Called By**: Agent (LLM decides to run command)

**Input**: `{"command": "python --version", "approved": true}`

**Output**: 
```json
{
  "ok": true,
  "stdout": "Python 3.11.0",
  "stderr": "",
  "returncode": 0
}
```

**Safety Gates**:
- ✅ Requires `approved=true`
- ✅ Allowlist enforcement (only whitelisted commands)
- ✅ No shell injection (no `shell=True`)
- ✅ Timeout (30 seconds max)
- ✅ Output capped (8KB max)

---

## 🔐 Security Considerations

### 1. Terminal Execution

**Risk**: Agent could run malicious commands

**Mitigation**:
- Approval gate: Requires `approved=true` flag
- Allowlist: Only whitelisted executables allowed
- No shell: No `shell=True` (prevents injection)
- Timeout: 30s max (prevents infinite loops)
- Output cap: 8KB max (prevents spam)

**User Control**: User must explicitly approve terminal commands

### 2. Tool Dispatch

**Risk**: LLM could call wrong tool or malformed args

**Mitigation**:
- Pydantic validation on all inputs
- Try/except around all tool calls
- Tool responses wrapped in `{"ok": bool, "error": str}` format

### 3. WE Server

**Risk**: Malformed input could crash server

**Mitigation**:
- Pydantic request validation
- Torch tensor size checks
- Fallback stub (returns zeros if model not available)
- Device handling (CPU/GPU gracefully)

---

## 🚀 Deployment

### Local Development (Recommended)

```bash
# Terminal 1: WE Server
cd we_server
pip install -r requirements.txt
uvicorn app:app --reload --port 8081

# Terminal 2: Agent Server
cd ollama_we_agent
pip install -r requirements.txt
export WE_HTTP=http://localhost:8081
uvicorn app:app --reload --port 8090

# Terminal 3: Ollama (or auto-running)
ollama serve  # (usually already running)

# Terminal 4: Test
curl -X POST http://localhost:8090/ask \
  -d '{"message":"What tools do I have?"}'
```

### Docker Compose

```yaml
# docker-compose.yml at project root

version: "3.9"
services:
  ollama:
    image: ollama/ollama:latest
    ports: ["11434:11434"]
    
  we_server:
    build: ./we_server
    ports: ["8081:8081"]
    
  agent:
    build: ./ollama_we_agent
    ports: ["8090:8090"]
    environment:
      WE_HTTP: http://we_server:8081
```

Deploy:
```bash
docker-compose up --build
```

### Production (Kubernetes)

See [DEPLOYMENT.md](DEPLOYMENT.md) for K8s manifests.

---

## 📊 Performance Characteristics

| Operation | Time (ms) | Notes |
|-----------|-----------|-------|
| Agent /ask (first) | 3000-10000 | Ollama model warmup |
| Agent /ask (subsequent) | 1000-3000 | LLM inference only |
| docs_search (100 chunks) | 50-200 | TF-IDF vectorization |
| we_encode (stub) | 50-100 | Returns zeros |
| we_encode (real, CPU) | 1000-5000 | Graph forward pass |
| we_encode (real, GPU) | 100-500 | GPU acceleration |

---

## 🔧 Troubleshooting

### "Agent can't reach WE server"
- Check: `curl http://localhost:8081/health`
- Fix: Ensure `WE_HTTP=http://localhost:8081` is set in agent terminal

### "Ollama not responding"
- Check: `curl http://localhost:11434/api/health`
- Fix: Pull model: `ollama pull qwen2.5-coder`

### "WE model not loading"
- Check: `curl http://localhost:8081/we/version` (should show `we_available: true`)
- Fix: See we_server/INTEGRATION.md

---

## 📚 Documentation

- [ollama_we_agent/README.md](../ollama_we_agent/README.md) — Agent docs
- [we_server/README.md](../we_server/README.md) — WE server docs
- [we_server/INTEGRATION.md](../we_server/INTEGRATION.md) — How to wire real WE model
- [SETUP.md](../we_server/SETUP.md) — End-to-end setup guide

---

**Architecture complete!** Ready to run three-tier system. ✅
