# Quick Start - WE Agent Runtime

## 30-Second Setup

### 1. Install
```bash
cd we_agent_runtime
pip install -r requirements.txt
```

### 2. API Key
**Windows**:
```powershell
$env:OPENAI_API_KEY = "sk-your-key-here"
```

**Mac/Linux**:
```bash
export OPENAI_API_KEY="sk-your-key-here"
```

### 3. Run
```bash
python app.py
```

You'll see:
```
INFO:     Uvicorn running on http://0.0.0.0:8090
```

### 4. Test
```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"What is World Engine?"}'
```

Expected response:
```json
{
  "ok": true,
  "reply": "World Engine is a full-stack IDE that...",
  "steps": 2
}
```

---

## What Just Happened?

✅ Agent runtime started  
✅ OpenAI API connected  
✅ Ready for requests  

You can now:

- **Call from frontend**: Add client to `frontend/src/services/agentService.ts`
- **Call from backend**: Proxy `/ai/ask` endpoint
- **Populate KB**: Drop `.md` files in `kb/` folder
- **Approve terminal**: Set `approved=true` to let agent run commands

---

## Next: Add Docs

Drop markdown files in the `kb/` folder:

```bash
cp ../docs/ARCHITECTURE.md kb/
cp ../SETUP.md kb/
```

Then ask:
```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"Based on my docs, what is the architecture?"}'
```

Agent will search your docs and cite them.

---

## Next: Integrate with Frontend/Backend

See [INTEGRATION.md](INTEGRATION.md) for 4 options:

1. **Standalone service** (simplest, recommended)
2. **Backend proxy** (better for prod)
3. **Embedded in backend** (integrated)
4. **WebSocket real-time** (advanced)

Pick option 1 or 2 to start.

---

## Next: Approve Terminal Access

Agent can run safe commands (python, npm, git, etc.) with your approval.

When agent suggests:
```
terminal_run(command="npm install", approved=false)
```

You can:
1. **Read the command carefully**
2. **Approve it**: Set `approved=true` and call again
3. **Run manually**: Copy command and execute yourself

This is the safe way to give AI agent access to your system.

---

## Troubleshooting

**"OPENAI_API_KEY not set"**
- Windows: `$env:OPENAI_API_KEY = "sk-..."`  
- Mac/Linux: `export OPENAI_API_KEY="sk-..."`

**"Port 8090 already in use"**
- Kill other process: `netstat -an | findstr 8090` (Windows)
- Or use different port: `python app.py --port 8091`

**"Agent not responding"**
- Check: `curl http://localhost:8090/health`
- View logs in terminal

**"No docs found"**
- Add files to `kb/` folder
- Call `curl http://localhost:8090/docs/rebuild`

---

## Security Checklist

✅ **API key**: Server-side only (set in environment, not code)
✅ **Terminal**: Allowlist + approval gate
✅ **CORS**: Restricted to your frontend domain
✅ **Timeouts**: 30s per command, 60s per request

---

**You're ready!** 🚀

Next, add your docs to `kb/` and wire it to your frontend.

See [README.md](README.md) for full API reference.
