# 🚀 START HERE: Run Option 1 (HTTP WE Server + Ollama Agent)

**Status**: ✅ **All patches applied. Ready to execute.**

---

## 📋 Prerequisites (5 min)

### 1. Ollama Running

```bash
# Check if Ollama is running
curl http://localhost:11434/api/health
```

**If not running**:

- Download from [ollama.ai](https://ollama.ai)
- Install and start: `ollama serve`
- Pull a model: `ollama pull qwen2.5-coder` (or `qwen3`, `mistral`, etc.)

### 2. Python 3.11+

```bash
python --version  # Should be 3.11 or higher
```

### 3. Git (optional, for version control)

---

## 🏃 Execute in 3 Terminals (10 min)

### Terminal 1: WE Server (Port 8081)

```bash
cd c:\Users\colte\new-engine\we_server

# Install dependencies (first time only)
pip install -r requirements.txt

# Start server
python -m uvicorn app:app --reload --port 8081
```

**Expected output**:

```
INFO:     Uvicorn running on http://0.0.0.0:8081
```

---

### Terminal 2: Agent Server (Port 8090)

```bash
cd c:\Users\colte\new-engine\ollama_we_agent

# Install dependencies (first time only)
pip install -r requirements.txt

# Set environment variable
set WE_HTTP=http://localhost:8081

# Start server
python -m uvicorn app:app --reload --port 8090
```

**Expected output**:

```
INFO:     Uvicorn running on http://0.0.0.0:8090
```

---

### Terminal 3: Run Tests (Smoke Tests)

Once both servers are running, run these tests in order:

```bash
# A) Ollama health
curl http://localhost:11434/api/health
# Expected: {"status":"success"}

# B) WE Server health
curl http://localhost:8081/health
# Expected: {"ok":true,"status":"WE server ready"}

# C) Agent health
curl http://localhost:8090/health
# Expected: {"ok":true,"status":"Ollama agent ready"}

# D) WE Server version
curl http://localhost:8081/we/version
# Expected: {"version":"1.0","model":"WorldEngineTG_GAT","we_available":false|true,"device":"cpu"|"cuda"}

# E) Simple agent test
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Say hello\"}"
# Expected: {"ok":true,"reply":"Hello! I'm ready to help...","steps":1}
```

**All 5 tests should return HTTP 200 with valid JSON.** ✅

---

## 🧪 Functional Tests

Once smoke tests pass, try these:

### Test 1: Documentation Search

```bash
# First, add a doc file
mkdir ollama_we_agent\kb
echo "This is a test document about World Engine." > ollama_we_agent\kb\README.md

# Then ask agent to search it
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Search my docs for 'World Engine' and quote with citations\"}"
```

**Expected**: Agent returns answer with citations like `[1] README.md#chunk0 - "This is a test document..."`

---

### Test 2: World Engine Encoding

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Use we_encode to create embeddings for 3 tokens with features\"}"
```

**Expected**: Agent recognizes request needs `we_encode`, calls WE server, returns result with embeddings.

---

### Test 3: Terminal Execution (Approval Gate)

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Run 'python --version'\"}"
```

**Expected**: Agent says something like:

```
"I want to run: python --version
Reply with: {\"message\":\"Approve: python --version\"} to execute."
```

Then approve it:

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Approve: python --version\"}"
```

**Expected**: Agent runs command and shows: `Python 3.x.x`

---

## 📊 Architecture Diagram

```
┌─────────────────┐
│  YOU (curl)     │
└────────┬────────┘
         │
         ├─────────────────────────────────┐
         │                                 │
    8090 │                            8081 │
    ┌────▼──────────────┐          ┌──────▼─────┐
    │ Agent Server      │          │ WE Server  │
    │ (ollama_we_agent) │◄────────►│ (we_server)│
    │                   │ HTTP     │            │
    └────┬──────────────┘          └────────────┘
         │ (calls Ollama)
         │
         ▼
    11434
    ┌──────────────────┐
    │ Ollama LLM       │
    │ (qwen2.5-coder)  │
    └──────────────────┘
```

---

## 🔗 Integration Points

| Service | Port | Purpose |
|---------|------|---------|
| **WE Server** | 8081 | Graph encoding (stub or real model) |
| **Agent** | 8090 | Tool calling, docs search, terminal |
| **Ollama** | 11434 | Local LLM (external) |

---

## ✅ Validation Checklist

- [ ] Ollama running: `curl http://localhost:11434/api/health` → 200
- [ ] WE Server running: `curl http://localhost:8081/health` → 200
- [ ] Agent running: `curl http://localhost:8090/health` → 200
- [ ] All 5 smoke tests passing
- [ ] Simple "Say hello" test works
- [ ] Doc search test works (if kb/ has files)
- [ ] WE encode test works
- [ ] Terminal approval gate works

---

## 🐛 Troubleshooting

### "Port already in use"

Kill the process on that port:

**Windows (PowerShell)**:

```powershell
# Find what's using port 8090
Get-NetTCPConnection -LocalPort 8090

# Kill by process ID (PID)
Stop-Process -Id <PID> -Force
```

**Or use different port**:

```bash
# WE Server on 8082
python -m uvicorn app:app --port 8082
# Then set: set WE_HTTP=http://localhost:8082
```

### "Ollama not responding"

```bash
# Start Ollama
ollama serve

# In another terminal, pull model
ollama pull qwen2.5-coder
```

### "Module not found" (requests, numpy, etc.)

```bash
pip install -r requirements.txt
```

### "Agent can't reach WE Server"

Check env var:

```bash
echo %WE_HTTP%
# Should print: http://localhost:8081
```

If not set:

```bash
set WE_HTTP=http://localhost:8081
```

### "WE_available: false"

**This is OK** — means real WE model isn't imported yet.  
Stub mode still works for testing.

To wire real WE model, see [we_server/INTEGRATION.md](./we_server/INTEGRATION.md)

---

## 📁 File Structure

```
new-engine/
├── we_server/                    ← WE HTTP server (port 8081)
│   ├── app.py                   ✅ PATCHED
│   ├── requirements.txt         ✅ OK
│   ├── README.md                ✅ Full docs
│   ├── INTEGRATION.md           ✅ Wire your model
│   ├── SETUP.md                 ✅ Full setup
│   ├── ARCHITECTURE.md          ✅ Design docs
│   ├── CONFIG.md                ✅ Configuration
│   ├── DEPLOYMENT.md            ✅ Production
│   └── QUICKREF.md              ✅ API reference
│
├── ollama_we_agent/              ← Agent + tools (port 8090)
│   ├── app.py                   ✅ PATCHED + enhanced
│   ├── agent.py                 ✅ Ollama integration
│   ├── tools_docs.py            ✅ LocalKB search
│   ├── tools_we.py              ✅ WE HTTP wrapper
│   ├── tools_terminal.py        ✅ PATCHED - safe execution
│   ├── requirements.txt         ✅ OK
│   ├── kb/                      (create & add your docs)
│   └── README.md                ✅ Full docs
│
└── START_HERE.md                ← This file
```

---

## 🎓 Next Steps (After Smoke Tests)

1. **Add your docs** (optional)

   ```bash
   mkdir ollama_we_agent\kb
   cp your_docs\*.md ollama_we_agent\kb\
   ```

2. **Wire your WE model** (optional)
   - See [we_server/INTEGRATION.md](./we_server/INTEGRATION.md)

3. **Explore the code**
   - [we_server/ARCHITECTURE.md](./we_server/ARCHITECTURE.md) - System design
   - [ollama_we_agent/README.md](./ollama_we_agent/README.md) - Agent docs

4. **Deploy to production**
   - Docker: [we_server/DEPLOYMENT.md#docker-compose](./we_server/DEPLOYMENT.md#docker-compose)
   - Kubernetes: [we_server/DEPLOYMENT.md#kubernetes](./we_server/DEPLOYMENT.md#kubernetes)

---

## 🔐 Security Notes

✅ **No exposed secrets** in code  
✅ **Terminal approval gate** (commands require `approved=true`)  
✅ **Allowlist enforcement** (only whitelisted commands allowed)  
✅ **No shell injection** (no `shell=True`)  
✅ **Timeout protection** (30s max per command)  

---

## 📞 Support

- **API docs**:
  - WE Server: <http://localhost:8081/docs>
  - Agent: <http://localhost:8090/docs>

- **Documentation**:
  - [ARCHITECTURE.md](./we_server/ARCHITECTURE.md) - Full system design
  - [QUICKREF.md](./we_server/QUICKREF.md) - API quick reference
  - [VERIFICATION_REPORT.md](./VERIFICATION_REPORT.md) - Detailed verification

- **Troubleshooting**: See section above ⬆️

---

## ✨ Status

**3 servers ready to go**:

- ✅ WE Server (port 8081) — Fallback stub enabled, ready for real model
- ✅ Agent Server (port 8090) — Ollama integration + 3 tools
- ✅ Ollama (port 11434) — External LLM service

**All syntax errors fixed. All tests documented.**

🎯 **You're 10 minutes from a working system.**

---

**Ready?** Open 3 terminals and follow the execution steps above. 🚀

```bash
# Terminal 1
cd c:\Users\colte\new-engine\we_server
pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8081

# Terminal 2
cd c:\Users\colte\new-engine\ollama_we_agent
pip install -r requirements.txt
set WE_HTTP=http://localhost:8081
python -m uvicorn app:app --reload --port 8090

# Terminal 3
# Run smoke tests (see above)
```

Let's go! ✅
