# FREE Ollama Agent for World Engine

**🎉 No API costs!** Local LLM agent using Ollama + your machine's compute.

A lightweight agent runtime combining:

✅ **Local LLM** (Ollama, free, runs offline)  
✅ **Local Doc Search** (TF-IDF retrieval + citations)  
✅ **World Engine Integration** (graph reasoning, narrative generation)  
✅ **Safe Terminal Control** (explicit approval gate)  
✅ **Tool Calling** (function dispatch via Ollama API)  

---

## 1️⃣ Install Ollama + Model

### Download Ollama

- [ollama.ai](https://ollama.ai) - Windows, macOS, Linux

### Pull a Model

Ollama API at `http://localhost:11434/api`. Models come with **tool calling support** 🛠️

```bash
# Fast, coding-focused (recommended for World Engine)
ollama pull qwen2.5-coder

# Or balanced:
ollama pull qwen3
ollama pull llama3.2
```

Ollama server auto-runs in background. To verify:

```bash
curl http://localhost:11434/api/health
# {"status":"success"}
```

---

## 2️⃣ Setup Agent

### Directory Structure

```
ollama_we_agent/
  ├── app.py
  ├── agent.py
  ├── tools_docs.py
  ├── tools_terminal.py
  ├── tools_we.py
  ├── requirements.txt
  ├── kb/              ← your docs go here
  ├── README.md
  └── QUICKSTART.md
```

### Install Dependencies

```bash
cd ollama_we_agent
pip install -r requirements.txt
```

### Run Server

```bash
uvicorn app:app --reload --port 8090
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8090
```

---

## 3️⃣ Call the Agent

### First Request

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"What is this World Engine project?"}'
```

### Response Format

```json
{
  "ok": true,
  "reply": "Based on [1] docs#chunk5, World Engine is...",
  "steps": 3
}
```

---

## 🛠️ Three Tools Built In

### 1. docs_search 📚

Search your local KB and get citations:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Search docs for FastAPI optimization tips"
  }'
```

Agent calls: `docs_search(query="FastAPI optimization", topk=5)`

Returns chunks with stable citations: `[1] ARCHITECTURE.md#chunk3`

### 2. we_encode 🧠

Call World Engine for graph reasoning:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Encode this graph in WE: nodes=[Hero,Dragon], edges=[(Hero,fights,Dragon)]"
  }'
```

Agent calls: `we_encode(payload={...your graph...})`

Expects WE server on `http://localhost:8081` (configurable).

### 3. terminal_run 🔒

Execute terminal commands **with explicit approval**:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Run python --version for me"
  }'
```

Model suggests: 
```
terminal_run(command="python --version", approved=false)
```

Agent responds:
```
"Approval required. To run: python --version, call terminal_run with approved=true"
```

You decide: Run with `approved=true` or skip.

**Allowlist** (security):
```
python, python3, pip, pip3
node, npm, pnpm
git
ls, dir, cat, type, echo
```

---

## 📚 Adding Docs

Drop `.md` or `.txt` files in `kb/`:

```bash
cp ../docs/ARCHITECTURE.md kb/
cp ../SETUP.md kb/
cp ../PROJECT_OVERVIEW.md kb/
```

Agent will search them automatically. Citations are deterministic:

Same query → same top chunks → reproducible answers.

---

## 🌍 World Engine Integration

The agent calls WE via HTTP POST:

```
Agent → POST http://localhost:8081/we/encode 
      → WE responds with embeddings/narrative
```

### Your WE Server Needs

Expose **`POST /we/encode`** endpoint:

```python
# your_we_server.py
@app.post("/we/encode")
def we_encode(payload: dict):
    # payload = {
    #   "nodes": [...],
    #   "edges": [...],
    #   "feat_rows": [...],
    #   ... whatever structure your WE expects
    # }
    z, narrative = your_we_module.encode(payload)
    return {
        "embeddings": z.tolist(),
        "narrative": narrative,
    }
```

Agent is ready now! 🚀

---

## 🔧 Configuration

Environment variables (all optional):

```bash
# Ollama
OLLAMA_MODEL=qwen2.5-coder       # default: qwen3
OLLAMA_BASE=http://localhost:11434

# KB
KB_DIR=kb

# Terminal
TERM_CWD=.                        # working directory for commands

# World Engine
WE_HTTP=http://localhost:8081     # WE server URL
```

### Example .env File

Create `.env` in `ollama_we_agent/`:

```
OLLAMA_MODEL=qwen2.5-coder
OLLAMA_BASE=http://localhost:11434
KB_DIR=kb
TERM_CWD=.
WE_HTTP=http://localhost:8081
```

Load it:

```bash
python -m dotenv load .env
uvicorn app:app --reload --port 8090
```

---

## 📊 System Prompt (Customize Behavior)

Default prompt enforces:
- Cite docs with `[n] doc_id#chunkX`
- Require approval for terminal (`approved=true`)
- Use WE for graph tasks
- Keep answers precise

Override per request:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Generate a narrative about a knight",
    "system_prompt": "You are a creative storyteller for World Engine. Use we_encode to embed character relationships and generate immersive narratives."
  }'
```

---

## ⚡ Performance Notes

**Latency** (per request):

- **docs_search**: ~10-50ms (local TF-IDF)
- **ollama_chat**: ~1-10s (depends on model size + machine)
- **terminal_run**: ~100ms - many seconds (command dependent)
- **we_encode**: ~1-5s (depends on your WE implementation)

**Model Recommendations**:

| Model | Size | Speed | Coding | Tool Calling |
|-------|------|-------|--------|--------------|
| qwen2.5-coder | 7B | ⚡⚡⚡ | ⭐⭐⭐⭐⭐ | ✅ |
| qwen3 | 14B | ⚡⚡ | ⭐⭐⭐⭐ | ✅ |
| llama3.2 | 11B | ⚡⚡ | ⭐⭐⭐ | ✅ |

Download models once; they cache locally (~4-15GB).

---

## 🔐 Safety

✅ **No cloud API calls** (offline)  
✅ **No data sent to OpenAI** (local compute)  
✅ **Terminal approval required** (explicit `approved=true`)  
✅ **Command allowlist** (no arbitrary executables)  
✅ **Timeout enforcement** (30s max per command)  

---

## 📋 Quick Checklist

- [ ] Install Ollama from ollama.ai
- [ ] Run `ollama pull qwen2.5-coder`
- [ ] `cd ollama_we_agent && pip install -r requirements.txt`
- [ ] `uvicorn app:app --reload --port 8090`
- [ ] Test: `curl http://localhost:8090/health`
- [ ] Add docs to `kb/`
- [ ] Call `/ask` endpoint
- [ ] Set up WE integration (see below)

---

## 🎯 Next: WE Integration

**Quick question** (so I wire it perfectly):

### Do you want WE to run:

**Option 1** (Recommended for MVP): **Separate Python service** (HTTP `/we/encode`)
- Agent calls: `POST http://localhost:8081/we/encode`
- You run: `python we_server.py` separately
- Pros: Modular, can scale WE independently
- Cons: Manage 2 services

**Option 2**: **Imported directly** in agent process
- Agent imports: `from world_engine import encode`
- Same venv, same process
- Pros: Simple, no network overhead
- Cons: Heavier process, shared dependencies

**Reply "Option 1" or "Option 2"** and I'll create the matching WE server scaffold! 🚀

---

**Status**: ✅ Agent ready to use. Just add docs + pick WE integration option.

See [QUICKSTART.md](QUICKSTART.md) for fast setup.
