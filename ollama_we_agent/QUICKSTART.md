# Ollama Agent - Quick Start (5 Minutes)

## 1. Install Ollama + Model (2 min)

```bash
# Download from https://ollama.ai

# Then pull a model (downloads ~7-14GB, one time)
ollama pull qwen2.5-coder
# or: ollama pull qwen3
# or: ollama pull llama3.2
```

Verify Ollama is running:

```bash
curl http://localhost:11434/api/health
# {"status":"success"}
```

## 2. Install Agent (1 min)

```bash
cd ollama_we_agent
pip install -r requirements.txt
```

## 3. Start Agent (30 sec)

```bash
uvicorn app:app --reload --port 8090
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8090
```

## 4. Call It (30 sec)

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"What can you do?"}'
```

Expected:
```json
{
  "ok": true,
  "reply": "I can search your local docs, call World Engine, and run approved terminal commands...",
  "steps": 2
}
```

✅ **Done!** You have a free local agent running.

---

## Next: Add Your Docs

Drop `.md` files in `kb/`:

```bash
cp ../docs/ARCHITECTURE.md kb/
```

Ask the agent:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"Based on my docs, what is World Engine architecture?"}'
```

---

## Integration Options

**Frontend**: Add HTTP client calling `/ask` endpoint

**Backend**: Proxy `/ask` from your FastAPI server

**Terminal**: Manually test with curl (shown above)

---

## Features

✅ **Local LLM** (no API costs, offline)  
✅ **Doc Search** (TF-IDF + citations)  
✅ **Tool Calling** (docs_search, we_encode, terminal_run)  
✅ **Safe Terminal** (approval required)  

---

## Customization

### Change Model

```bash
export OLLAMA_MODEL=llama3.2
uvicorn app:app --port 8090
```

### Change System Prompt

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Generate a story",
    "system_prompt": "You are a creative writer. Use we_encode for narratives."
  }'
```

### Terminal Approval

Model will suggest:
```
terminal_run(command="python setup.py", approved=false)
```

To run, call with `approved=true`:
```
terminal_run(command="python setup.py", approved=true)
```

---

## Troubleshooting

**"Cannot connect to Ollama"**
- Run `ollama` separately (GUI or background)
- Check: `curl http://localhost:11434/api/health`

**"Model not found"**
- Run `ollama pull qwen2.5-coder`
- Models cache locally; one-time download

**"Agent is slow"**
- First request warms up the model (~5-10s)
- Subsequent requests are faster
- Use smaller model (qwen2.5-coder) for speed

**"Port 8090 in use"**
- Kill process on that port, or use different port:
- `uvicorn app:app --port 8091`

---

See [README.md](README.md) for full docs and WE integration options.

**Ready?** Start Ollama, install deps, run server, call `/ask`. Done! 🚀
