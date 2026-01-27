# End-to-End Setup & Testing

How to run **both servers** locally and test them together.

---

## 🎯 Three Services (Fully Local)

```
┌─ Ollama (port 11434, auto-running)
│
├─ WE Server (port 8081)
│  └── Exposes POST /we/encode
│
└─ Ollama Agent Server (port 8090)
   └── Exposes POST /ask
       └── Calls WE server internally
```

---

## ⚡ Quick Setup (5 Steps)

### Step 1: Install Ollama + Model

```bash
# Download from ollama.ai

# Verify running:
curl http://localhost:11434/api/health
# {"status":"success"}

# Pull a model:
ollama pull qwen2.5-coder
```

### Step 2: Start WE Server (Terminal 1)

```bash
cd we_server
pip install -r requirements.txt
uvicorn app:app --reload --port 8081
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8081
```

### Step 3: Start Ollama Agent Server (Terminal 2)

```bash
cd ollama_we_agent
pip install -r requirements.txt
export WE_HTTP=http://localhost:8081
uvicorn app:app --reload --port 8090
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8090
```

### Step 4: Add Docs to Agent (Optional)

```bash
# Copy your docs to KB
cp ../docs/ARCHITECTURE.md ollama_we_agent/kb/
cp ../docs/SETUP.md ollama_we_agent/kb/
```

### Step 5: Call Agent (Terminal 3)

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"What tools do I have?"}'
```

Expected response:
```json
{
  "ok": true,
  "reply": "You have three tools: 1. docs_search (search KB), 2. we_encode (World Engine), 3. terminal_run (terminal commands with approval)",
  "steps": 1
}
```

---

## 🧪 Test Each Tool

### Test 1: docs_search

```bash
curl -X POST http://localhost:8090/ask \
  -d '{"message":"Search my docs for architecture and explain with citations"}'
```

Agent will search `kb/` and return chunks with citations like `[1] ARCHITECTURE.md#chunk0`.

### Test 2: we_encode

```bash
curl -X POST http://localhost:8090/ask \
  -d '{"message":"Use World Engine to encode: Hero fights Dragon for treasure"}'
```

Agent will:
1. Extract graph: nodes=[Hero, Dragon, Treasure], edges=[...]
2. Call WE server: `POST http://localhost:8081/we/encode`
3. Return embeddings + narrative

### Test 3: terminal_run

```bash
curl -X POST http://localhost:8090/ask \
  -d '{"message":"Run python --version"}'
```

Agent will suggest command but require approval. To approve:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Approve: python --version",
    "system_prompt": "The user approved running: python --version"
  }'
```

---

## 🔍 Health Checks

### Check Ollama

```bash
curl http://localhost:11434/api/health
# {"status":"success"}
```

### Check WE Server

```bash
curl http://localhost:8081/health
# {"ok":true,"status":"WE server ready"}
```

### Check Agent Server

```bash
curl http://localhost:8090/health
# {"ok":true,"status":"Ollama agent ready"}
```

### Check WE Model Available

```bash
curl http://localhost:8081/we/version
# {"version":"1.0","model":"WorldEngineTG_GAT","we_available":false,"device":"cpu"}
```

If `we_available: true` → your real WE model is loaded!

---

## 🚀 End-to-End Flow (Diagram)

```
USER REQUEST (curl)
        │
        ▼
   Agent Server (:8090)
        │
        ├─ Parse: "Encode graph in WE"
        ├─ Call LLM: Ollama (:11434)
        ├─ LLM suggests: we_encode(...)
        ├─ Dispatch: tools/we.py
        │  │
        │  └─ POST http://localhost:8081/we/encode
        │     │
        │     ▼
        │   WE Server (:8081)
        │   ├─ Load model (or stub)
        │   ├─ Forward pass: tok, pos, feat, lengths
        │   └─ Return: {z, feat_hat, role_logits, mask}
        │     │
        │     └─ Back to Agent
        │
        ├─ Format response
        └─ Return to user
```

---

## 🐛 Debugging

### Agent can't reach WE server

**Error**: "Connection refused" on port 8081

**Check**:
- WE server running? `curl http://localhost:8081/health`
- Env var set? `echo $WE_HTTP` (should be `http://localhost:8081`)
- Firewall allowing localhost:8081?

**Fix**:
```bash
# In agent terminal, set env var explicitly:
export WE_HTTP=http://localhost:8081
uvicorn app:app --reload --port 8090
```

### Ollama not responding

**Error**: Agent timeout on Ollama call

**Check**:
- Ollama running? `curl http://localhost:11434/api/health`
- Model pulled? `ollama list` (should show `qwen2.5-coder`)

**Fix**:
```bash
# Start Ollama (might need GUI or background)
ollama serve

# Or in another terminal:
ollama pull qwen2.5-coder
```

### WE model not loading

**Error**: `we_available: false` in `/we/version`

**Check**:
- WE code on PYTHONPATH?
  ```bash
  export PYTHONPATH=$PYTHONPATH:..
  python -c "from world_engine_tg_gat import WorldEngineTG_GAT"
  ```

**Fix**:
- See [INTEGRATION.md](INTEGRATION.md) in we_server

---

## 🎯 Common Test Cases

### Case 1: Agent + Docs (No WE, No Terminal)

```bash
# 1. Add doc to KB
cp ../docs/README.md ollama_we_agent/kb/

# 2. Ask agent about doc
curl -X POST http://localhost:8090/ask \
  -d '{"message":"Based on my docs, summarize the project with citations"}'

# 3. Agent searches KB, returns [1] README.md#chunk0 - "..."
```

### Case 2: Agent + WE Encoding

```bash
# 1. Start WE server (port 8081)
# 2. Start agent (port 8090, WE_HTTP=http://localhost:8081)

# 3. Ask agent
curl -X POST http://localhost:8090/ask \
  -d '{"message":"Generate a narrative about a quest using WE"}'

# 4. Agent encodes graph with WE, returns narrative
```

### Case 3: Full Pipeline (Docs + WE + Terminal)

```bash
# 1. Add docs to KB
cp ../docs/*.md ollama_we_agent/kb/

# 2. Start all three services (Ollama, WE, Agent)

# 3. Ask agent complex question
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Search my docs for World Engine architecture, explain with citations, then use we_encode to generate a sample graph encoding"
  }'

# 4. Agent:
#    - docs_search("World Engine architecture")
#    - Returns: [1] ARCHITECTURE.md#chunk2 - "..."
#    - we_encode({"nodes": [...], "edges": [...]})
#    - Returns: z embeddings, narrative
#    - Final response: "Based on [1], World Engine is... I encoded a sample graph..."
```

---

## 📊 Performance Monitoring

### Agent response time

```bash
time curl -X POST http://localhost:8090/ask \
  -d '{"message":"What is World Engine?"}'
```

**Typical**:
- First request: 3-10s (Ollama model warmup)
- Subsequent: 1-3s

### WE encoding time

```bash
time curl -X POST http://localhost:8081/we/encode \
  -d '{
    "tok_ids": [[1,2,3]],
    "pos_ids": [[0,1,2]],
    "feat_rows": [[[0.1,0.2,0.3]]],
    "lengths": [3]
  }'
```

**Typical**:
- Stub mode: ~50ms
- Real WE (CPU): 1-5s
- Real WE (GPU): 100-500ms

---

## 🐳 Docker Compose (All Services)

Create `docker-compose.yml` at project root:

```yaml
version: "3.9"

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    command: serve

  we_server:
    build:
      context: ./we_server
    ports:
      - "8081:8081"
    depends_on:
      - ollama

  agent:
    build:
      context: ./ollama_we_agent
    ports:
      - "8090:8090"
    environment:
      WE_HTTP: http://we_server:8081
      OLLAMA_BASE: http://ollama:11434
    depends_on:
      - ollama
      - we_server

volumes:
  ollama_data:
```

Deploy:

```bash
docker-compose up --build
```

Then:

```bash
curl -X POST http://localhost:8090/ask \
  -d '{"message":"What is World Engine?"}'
```

---

## ✅ Checklist

- [ ] Ollama installed + model pulled
- [ ] WE server running on :8081
- [ ] Agent server running on :8090
- [ ] `curl http://localhost:8081/health` works
- [ ] `curl http://localhost:8090/health` works
- [ ] Docs in `ollama_we_agent/kb/`
- [ ] `WE_HTTP=http://localhost:8081` set in agent terminal
- [ ] Test agent call returns 200 OK
- [ ] All three tools working (docs_search, we_encode, terminal_run)

---

**Ready to go!** Start the three services and test. 🚀
