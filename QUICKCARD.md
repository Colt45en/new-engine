# 🚀 QUICK REFERENCE CARD

**Print this. Keep it handy.**

---

## ONE-LINE SUMMARY

**Three servers (WE, Agent, Ollama) + three tools (docs, encode, terminal) = Free local AI agent for your world engine.**

---

## THREE COMMANDS (Copy & Paste)

### Terminal 1: WE Server
```bash
cd c:\Users\colte\new-engine\we_server && pip install -r requirements.txt && python -m uvicorn app:app --reload --port 8081
```

### Terminal 2: Agent
```bash
cd c:\Users\colte\new-engine\ollama_we_agent && pip install -r requirements.txt && set WE_HTTP=http://localhost:8081 && python -m uvicorn app:app --reload --port 8090
```

### Terminal 3: Test
```bash
curl http://localhost:8090/ask -X POST -H "Content-Type: application/json" -d "{\"message\":\"Say hello\"}"
```

**Expected**: JSON response with "reply" field. ✅

---

## FIVE SMOKE TESTS

```bash
# 1. Ollama
curl http://localhost:11434/api/health

# 2. WE Server health
curl http://localhost:8081/health

# 3. Agent health
curl http://localhost:8090/health

# 4. WE version
curl http://localhost:8081/we/version

# 5. Agent ask
curl -X POST http://localhost:8090/ask -H "Content-Type: application/json" -d "{\"message\":\"Say hello\"}"
```

All should return HTTP 200 + JSON.

---

## THREE TOOLS

| Tool | Use | Example |
|------|-----|---------|
| **docs_search** | Search local KB | `"Search my docs for World Engine"` |
| **we_encode** | Graph encoding | `"Call we_encode to create embeddings"` |
| **terminal_run** | Run commands (approval required) | `"Run python --version"` |

---

## THREE SERVICES

| Service | Port | Tech | Start |
|---------|------|------|-------|
| **WE Server** | 8081 | FastAPI + PyTorch | Terminal 1 |
| **Agent** | 8090 | FastAPI + Ollama | Terminal 2 |
| **Ollama** | 11434 | LLM service | `ollama serve` |

---

## KEY ENDPOINTS

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/we/version` | GET | WE model status |
| `/we/encode` | POST | Encode graphs |
| `/ask` | POST | Agent query |

---

## ENVIRONMENT VARIABLES

| Var | Value | Set With |
|-----|-------|----------|
| `WE_HTTP` | `http://localhost:8081` | `set WE_HTTP=...` |
| `OLLAMA_BASE` | `http://localhost:11434` | (Optional) |
| `OLLAMA_MODEL` | `qwen2.5-coder` | (Optional) |

---

## QUICK TROUBLESHOOTING

| Issue | Fix |
|-------|-----|
| **Port in use** | `netstat -ano \| findstr :8081` then kill by PID |
| **Ollama not found** | `curl http://localhost:11434/api/health` or `ollama serve` |
| **Module not found** | `pip install -r requirements.txt` |
| **Agent can't reach WE** | Check `echo %WE_HTTP%` is set |
| **Slow first request** | Normal—Ollama loads model on first call |

---

## SECURITY GATES

- ✅ Terminal commands require `approved=true`
- ✅ Only whitelisted commands allowed
- ✅ No shell injection (shell=False)
- ✅ 30s timeout per command
- ✅ Output capped at 8KB

---

## DOCUMENTATION QUICK MAP

| Want to... | Read... | Time |
|------------|---------|------|
| **Get running** | START_HERE.md | 10 min |
| **Copy/paste** | PRE_LAUNCH_CHECKLIST.md | 5 min |
| **Understand** | we_server/ARCHITECTURE.md | 20 min |
| **Deploy** | we_server/DEPLOYMENT.md | 60 min |
| **Configure** | we_server/CONFIG.md | 15 min |
| **API ref** | we_server/QUICKREF.md | 5 min |
| **Wire model** | we_server/INTEGRATION.md | 15 min |

---

## STATUS

✅ Code: All syntax errors fixed  
✅ Docs: 15+ files, all aspects covered  
✅ Security: All gates in place  
✅ Testing: Smoke tests documented  
✅ Deployment: Docker + K8s ready  

**Verdict**: READY TO LAUNCH 🚀

---

## NEXT ACTION

👉 Open **[START_HERE.md](./START_HERE.md)**

Then follow the 3 terminal instructions.

---

Generated: 2026-01-22 | Keep this handy! 📌
