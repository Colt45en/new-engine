# ✅ Pre-Launch Checklist

**Copy this. Print it. Check off as you go.**

---

## 🟢 Code & Configuration (DONE ✅)

- [x] WE server syntax errors fixed (3 errors)
- [x] Agent server syntax errors fixed (1 error)
- [x] Agent system prompt enhanced with WE schema
- [x] No exposed API keys/passwords/secrets
- [x] All Pydantic models defined
- [x] All environment variables parameterized
- [x] Fallback stub enabled in WE server
- [x] Tool approval gate in place
- [x] Allowlist enforcement in terminal tool
- [x] Error handling in all functions

---

## 🟢 Documentation (DONE ✅)

- [x] START_HERE.md — Quick execution guide
- [x] VERIFICATION_REPORT.md — Detailed verification
- [x] READY_TO_DEPLOY.md — Go-live summary
- [x] we_server/README.md — Full WE server docs
- [x] we_server/INTEGRATION.md — Wire real model
- [x] we_server/SETUP.md — End-to-end setup
- [x] we_server/ARCHITECTURE.md — System design
- [x] we_server/CONFIG.md — Configuration reference
- [x] we_server/DEPLOYMENT.md — Production deployment
- [x] we_server/QUICKREF.md — API quick reference
- [x] we_server/INDEX.md — Documentation index

---

## 🔄 Pre-Execution Setup (DO NOW)

### Prerequisites

- [ ] Python 3.11+ installed
  ```bash
  python --version
  ```

- [ ] Ollama installed
  - [ ] Download from https://ollama.ai
  - [ ] Install & add to PATH

- [ ] Ollama running
  ```bash
  curl http://localhost:11434/api/health
  # Expected: {"status":"success"}
  ```

- [ ] Model pulled
  ```bash
  ollama pull qwen2.5-coder
  # Or: ollama pull qwen3, mistral, etc.
  ```

### Directories

- [ ] `we_server/` exists
- [ ] `we_server/app.py` exists
- [ ] `we_server/requirements.txt` exists
- [ ] `ollama_we_agent/` exists
- [ ] `ollama_we_agent/app.py` exists
- [ ] `ollama_we_agent/agent.py` exists
- [ ] `ollama_we_agent/tools_*.py` all exist (4 files)
- [ ] `ollama_we_agent/requirements.txt` exists

### Documentation

- [ ] `START_HERE.md` exists in project root
- [ ] `VERIFICATION_REPORT.md` exists in project root
- [ ] `READY_TO_DEPLOY.md` exists in project root
- [ ] `we_server/*.md` all exist (8 files)

---

## 🚀 Execution (FOLLOW IN ORDER)

### Terminal 1: WE Server

**Copy/paste exactly:**

```bash
cd c:\Users\colte\new-engine\we_server
pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8081
```

**Checkpoint:**
```
✓ No errors installing requirements
✓ Uvicorn starts
✓ Output shows: "INFO: Uvicorn running on http://0.0.0.0:8081"
```

**Status**: [ ] Ready

---

### Terminal 2: Agent Server

**Copy/paste exactly:**

```bash
cd c:\Users\colte\new-engine\ollama_we_agent
pip install -r requirements.txt
set WE_HTTP=http://localhost:8081
python -m uvicorn app:app --reload --port 8090
```

**Checkpoint:**
```
✓ No errors installing requirements
✓ WE_HTTP env var printed when you echo %WE_HTTP%
✓ Uvicorn starts
✓ Output shows: "INFO: Uvicorn running on http://0.0.0.0:8090"
```

**Status**: [ ] Ready

---

### Terminal 3: Smoke Tests

**Run each test in sequence. Expected: HTTP 200 + JSON.**

#### Test A: Ollama Health

```bash
curl http://localhost:11434/api/health
```

Expected:
```json
{"status":"success"}
```

Status: [ ] Pass

---

#### Test B: WE Server Health

```bash
curl http://localhost:8081/health
```

Expected:
```json
{"ok":true,"status":"WE server ready"}
```

Status: [ ] Pass

---

#### Test C: Agent Health

```bash
curl http://localhost:8090/health
```

Expected:
```json
{"ok":true,"status":"Ollama agent ready"}
```

Status: [ ] Pass

---

#### Test D: WE Server Version

```bash
curl http://localhost:8081/we/version
```

Expected:
```json
{"version":"1.0","model":"WorldEngineTG_GAT","we_available":false,"device":"cpu"}
```

(Note: `we_available: false` is OK — means real model not loaded)

Status: [ ] Pass

---

#### Test E: Agent Simple Query

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Say hello\"}"
```

Expected (approximately):
```json
{
  "ok": true,
  "reply": "Hello! I'm ready to help with documentation searches, World Engine encoding, or terminal commands. What would you like to do?",
  "steps": 1
}
```

Status: [ ] Pass

---

## ✅ Functional Tests (Optional, After Smoke Tests)

### Test F: Documentation Search

**Setup** (one time):

```bash
mkdir ollama_we_agent\kb
echo "World Engine is a graph encoding system." > ollama_we_agent\kb\README.md
```

**Test**:

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Search for 'World Engine' with citations\"}"
```

**Expected**: Response includes `[1] README.md#chunk0`

Status: [ ] Pass (optional)

---

### Test G: WE Encoding

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Call we_encode to create embeddings\"}"
```

**Expected**: Agent recognizes need for `we_encode`, calls WE server, returns result

Status: [ ] Pass (optional)

---

### Test H: Terminal Approval Gate

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Run python --version\"}"
```

**Expected**: Agent asks for approval (shows command, requests confirmation)

Then approve:

```bash
curl -X POST http://localhost:8090/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Approve: python --version\"}"
```

**Expected**: Command runs, output shown

Status: [ ] Pass (optional)

---

## 🐛 Troubleshooting

### Issue: Port 8081 Already in Use

**Fix**:
```bash
# Kill process using port 8081 (PowerShell)
Get-NetTCPConnection -LocalPort 8081 | Stop-Process -Force

# Or use different port
python -m uvicorn app:app --port 8082
# Then set: set WE_HTTP=http://localhost:8082
```

Status: [ ] Resolved

---

### Issue: Ollama Not Responding

**Fix**:
```bash
# Start Ollama in new terminal
ollama serve

# Pull model in another terminal
ollama pull qwen2.5-coder
```

Status: [ ] Resolved

---

### Issue: "Module not found"

**Fix**:
```bash
# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

Status: [ ] Resolved

---

### Issue: "Can't connect to WE server"

**Fix**:
```bash
# Check env var is set
echo %WE_HTTP%
# Should show: http://localhost:8081

# If not set:
set WE_HTTP=http://localhost:8081
```

Status: [ ] Resolved

---

### Issue: "Agent slow / model not found"

**Fix**:
```bash
# First request loads LLM (~5-10s). Subsequent requests are faster.
# If model not available, pull it:
ollama pull qwen2.5-coder
```

Status: [ ] Resolved

---

## 🎯 Final Checklist

- [ ] All 5 smoke tests passing
- [ ] WE Server responding on port 8081
- [ ] Agent Server responding on port 8090
- [ ] Ollama running on port 11434
- [ ] No error messages in any terminal
- [ ] System prompt includes WE schema hint
- [ ] Terminal approval gate working
- [ ] No exposed secrets in code
- [ ] All documentation files created
- [ ] Ready for production? (optional — see DEPLOYMENT.md)

---

## 📋 Sign-Off

**All systems green?**

- [ ] Yes, everything works! → Proceed to next steps
- [ ] No, I have issues → Check troubleshooting above
- [ ] Yes, but I need help → Reference VERIFICATION_REPORT.md

---

## 🚀 Next Steps (After Passing All Tests)

1. **Add your documentation** (optional)
   ```bash
   cp your_docs/*.md ollama_we_agent/kb/
   ```

2. **Wire your WE model** (optional)
   - See [we_server/INTEGRATION.md](./we_server/INTEGRATION.md)

3. **Deploy to production** (optional)
   - Docker: [we_server/DEPLOYMENT.md#docker-compose](./we_server/DEPLOYMENT.md#docker-compose)
   - K8s: [we_server/DEPLOYMENT.md#kubernetes](./we_server/DEPLOYMENT.md#kubernetes)

---

**Status**: Ready to launch ✅

Copy this checklist. Run through it. Check off each item.

When all are checked, you're done. 🎉
