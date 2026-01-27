# Configuration & Environment

## Environment Variables

All optional. Defaults work out of the box.

```bash
# Ollama Configuration
OLLAMA_MODEL=qwen2.5-coder              # Model to use (default: qwen3)
OLLAMA_BASE=http://localhost:11434      # Ollama API base URL

# Knowledge Base
KB_DIR=kb                               # Folder with .md/.txt files

# Terminal Execution
TERM_CWD=.                              # Working directory for commands

# World Engine Integration
WE_HTTP=http://localhost:8081           # WE server URL (HTTP mode)
```

## Setup Methods

### Method 1: .env File (Easiest)

Create `ollama_we_agent/.env`:

```env
OLLAMA_MODEL=qwen2.5-coder
OLLAMA_BASE=http://localhost:11434
KB_DIR=kb
TERM_CWD=.
WE_HTTP=http://localhost:8081
```

Load with python-dotenv:

```bash
pip install python-dotenv
python -m dotenv -f .env
uvicorn app:app --reload --port 8090
```

### Method 2: Shell Environment

**Windows (PowerShell)**:

```powershell
$env:OLLAMA_MODEL = "qwen2.5-coder"
$env:OLLAMA_BASE = "http://localhost:11434"
uvicorn app:app --reload --port 8090
```

**macOS/Linux (bash/zsh)**:

```bash
export OLLAMA_MODEL=qwen2.5-coder
export OLLAMA_BASE=http://localhost:11434
uvicorn app:app --reload --port 8090
```

### Method 3: Inline

```bash
OLLAMA_MODEL=qwen2.5-coder OLLAMA_BASE=http://localhost:11434 uvicorn app:app --reload --port 8090
```

---

## Model Selection

### Recommended Models

| Model | Command | Size | Speed | Best For |
|-------|---------|------|-------|----------|
| qwen2.5-coder | `ollama pull qwen2.5-coder` | 7B | ⚡⚡⚡ Fast | Code gen + World Engine |
| qwen3 | `ollama pull qwen3` | 14B | ⚡⚡ Medium | General purpose |
| llama3.2 | `ollama pull llama3.2` | 11B | ⚡⚡ Medium | Strong reasoning |

### Download a Model

```bash
# Automatically downloads and caches (~4-15GB depending on model)
ollama pull qwen2.5-coder
```

Models are cached locally in:
- **Windows**: `%LOCALAPPDATA%\Ollama\models`
- **macOS**: `~/.ollama/models`
- **Linux**: `~/.ollama/models`

### Switch Models at Runtime

```bash
export OLLAMA_MODEL=llama3.2
uvicorn app:app --reload --port 8090
```

Or per-request:

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "...",
    "system_prompt": "..."
  }'
# Uses OLLAMA_MODEL from env
```

---

## Ollama Server Configuration

### Start Ollama

Ollama auto-starts as a service on most systems. To verify:

```bash
curl http://localhost:11434/api/health
# {"status":"success"}
```

### Change Ollama Port

If port 11434 is taken, run:

```bash
# macOS/Linux
OLLAMA_HOST=0.0.0.0:12000 ollama serve

# Then point agent to it:
export OLLAMA_BASE=http://localhost:12000
```

### Offline Mode

Once models are downloaded, Ollama works completely offline:

```bash
# No internet needed for inference
# Models cached locally
uvicorn app:app --reload --port 8090
# Agent works without network
```

---

## World Engine Configuration

### Option 1: HTTP Mode (Recommended)

Agent calls: `POST http://localhost:8081/we/encode`

Your WE server must expose this endpoint. Example:

```python
# your_we_server.py
from fastapi import FastAPI
import your_world_engine as we

app = FastAPI()

@app.post("/we/encode")
def we_encode(payload: dict):
    z, narrative = we.encode(payload)
    return {
        "embeddings": z.tolist(),
        "narrative": narrative,
    }

# Run: uvicorn your_we_server:app --port 8081
```

### Option 2: Embedded Import (Coming Soon)

```python
# agent.py would do:
from world_engine import encode
```

Point me to your WE codebase and I'll add this option!

---

## Knowledge Base Setup

### Add Docs

Copy `.md` or `.txt` files to `kb/`:

```bash
# Create if not exists
mkdir kb

# Add your docs
cp ../docs/ARCHITECTURE.md kb/
cp ../SETUP.md kb/
cp ../PROJECT_OVERVIEW.md kb/
```

### Supported Formats

- `.md` (Markdown) ✅
- `.txt` (Plain text) ✅
- Nested folders: `kb/docs/architecture.md` ✅
- Any encoding (auto-detected) ✅

### Rebuild KB Index

Agent rebuilds KB on first search. To force rebuild:

```bash
# Would be exposed as GET /docs/rebuild
# (Add this endpoint to app.py if you want)
```

### KB Performance

- **Search time**: ~50-100ms (NumPy TF-IDF)
- **Index size**: ~100KB - 1MB (depends on doc size)
- **Memory**: ~10-50MB for typical projects

---

## Terminal Execution Configuration

### Allowlist

Default commands:

```python
{
    "python", "python3", "pip", "pip3",
    "node", "npm", "pnpm",
    "git",
    "ls", "dir",
    "cat", "type",
    "echo",
}
```

### Customize Allowlist

Edit `tools_terminal.py`:

```python
DEFAULT_ALLOWLIST = {
    "python", "python3", "pip", "pip3",
    "node", "npm", "pnpm",
    "git",
    "ls", "dir", "cat", "type", "echo",
    "make",         # Add
    "cargo",        # Add
    "go",           # Add
}
```

### Approval Gate

Agent must call with `approved=true` to execute. Otherwise it asks for approval.

```python
# Model suggests:
terminal_run(command="python setup.py", approved=false)

# You approve:
terminal_run(command="python setup.py", approved=true)
```

### Working Directory

By default, terminal commands run in `.` (current dir).

Change with:

```bash
export TERM_CWD=/path/to/project
```

---

## Performance Tuning

### Reduce Latency

1. **Use smaller model**:
   ```bash
   ollama pull qwen2.5-coder  # 7B, fastest
   export OLLAMA_MODEL=qwen2.5-coder
   ```

2. **GPU acceleration** (if available):
   - Ollama auto-uses GPU if NVIDIA CUDA installed
   - Check: `nvidia-smi` (Windows/Linux)

3. **Increase timeout for slow machines**:
   - Edit `agent.py`: Change `timeout=60` to higher value

### Reduce Memory

- Use smaller model (qwen2.5-coder: ~7GB)
- Don't run other apps simultaneously
- KB is small (<1MB even for large projects)

---

## Debugging

### Check Ollama Health

```bash
curl http://localhost:11434/api/health
# {"status":"success"}
```

### Check Agent Health

```bash
curl http://localhost:8090/health
# {"ok":true,"status":"Ollama agent ready"}
```

### View Server Logs

```bash
uvicorn app:app --reload --port 8090 --log-level debug
```

### Test Tool Directly

```python
# test_tools.py
from tools_docs import LocalKB
from tools_terminal import TerminalTool
from tools_we import WETwitter

# Test KB
kb = LocalKB()
results = kb.search("architecture")
print(results)

# Test terminal
term = TerminalTool()
result = term.run("python --version", approved=True)
print(result)

# Test WE
we = WETwitter()
result = we.encode({"nodes": [], "edges": []})
print(result)
```

---

## Troubleshooting

**"Cannot connect to Ollama at http://localhost:11434"**

- Is Ollama running? Start it: `ollama serve` (or use GUI)
- Check port: `netstat -an | findstr 11434`
- Try: `curl http://localhost:11434/api/health`

**"Model 'qwen2.5-coder' not found"**

- Pull it: `ollama pull qwen2.5-coder`
- Check: `ollama list` (shows downloaded models)

**"Agent is very slow (10+ seconds per request)"**

- First request warms up model (~5-10s is normal)
- Subsequent requests are faster
- If still slow, use smaller model or check CPU usage

**"Out of memory"**

- Close other apps
- Use smaller model: `qwen2.5-coder` instead of `qwen3`
- Check: `free -h` (macOS/Linux) or Task Manager (Windows)

**"Terminal commands not executing"**

- Check allowlist: `python` in `DEFAULT_ALLOWLIST`?
- Model must call with `approved=true`
- Check logs for approval_required response

---

**Ready?** Pick your setup method above, start Ollama, install deps, run server. Done! 🚀
