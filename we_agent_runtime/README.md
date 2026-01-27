# WE Agent Runtime - README

A sophisticated AI agent runtime that combines:

✅ **Local Doc Search** (TF-IDF retrieval with citations)
✅ **World Engine Integration** (graph reasoning, narrative generation)  
✅ **Safe Terminal Control** (explicit approval gate)
✅ **OpenAI Tool Calling** (function calling with Responses API)

---

## Quick Start

### 1. Install

```bash
cd we_agent_runtime
pip install -r requirements.txt
```

### 2. Set API Key (server-side, secure)

**Windows (PowerShell)**:
```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:OPENAI_MODEL = "gpt-4o"
```

**macOS/Linux**:
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o"
```

### 3. Add Docs (optional)

Drop `.md` or `.txt` files in `kb/`:

```bash
cp ../docs/ARCHITECTURE.md kb/
cp ../SETUP.md kb/
```

### 4. Run Server

```bash
python app.py
# or
uvicorn app:app --reload --port 8090
```

### 5. Call It

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"Search docs for architecture patterns"}'
```

---

## API Endpoints

### POST /ask
Ask the agent a question. Returns final text response.

**Request**:
```json
{
  "message": "What is the project structure?",
  "system_prompt": "(optional) custom system prompt",
  "max_steps": 10
}
```

**Response**:
```json
{
  "ok": true,
  "reply": "Based on [1] PROJECT_OVERVIEW.md#chunk2, the structure is...",
  "steps": 3
}
```

### POST /ask/raw
Same as `/ask` but returns full agent loop details (for debugging).

### GET /docs/rebuild
Force rebuild of knowledge base index from `kb/` files.

### GET /health
Health check.

---

## Tools Available to Agent

### 1. **docs_search**
Search local knowledge base.

```json
{
  "query": "optimize performance",
  "topk": 5
}
```

Returns chunks with stable citations.

### 2. **we_encode**
Run World Engine graph reasoning.

```json
{
  "payload": {
    "tok_ids": [...],
    "pos_ids": [...],
    "feat_rows": [...],
    "lengths": [...]
  }
}
```

Supports both:
- **Local mode**: direct Python import (fast)
- **HTTP mode**: call separate WE server (flexible)

### 3. **terminal_run**
Execute a command. **Requires `approved=true`.**

```json
{
  "command": "python --version",
  "approved": false  // Agent must ask you first!
}
```

Safety guardrails:
- **No shell** (strict argv parsing)
- **Allowlist** (python, npm, git, etc.)
- **Timeout** (30s default)
- **cwd sandbox** (restricted to project dir)

---

## How It Works

### Agent Loop

1. User sends message
2. Agent receives tools spec (docs_search, we_encode, terminal_run)
3. Agent plans: "I'll search docs, then encode with WE"
4. Agent calls tools (e.g., `docs_search(query="..."))`)
5. Tools return results, fed back to agent
6. Agent repeats until final text response
7. Return to user with citations

### Terminal Safety

The agent **cannot** execute commands without your approval:

```python
terminal_run(
    command="python setup.py",
    approved=False  # ❌ Blocked
)
```

You must either:

1. **Ask agent directly**: "Run this approved command" + include `approved=true`
2. **Run manually**: copy the command from agent's suggestion and do it yourself

This is the recommended posture for AI agents with action capability.

---

## Configuration

### Environment Variables

```bash
OPENAI_API_KEY         # Required: your API key
OPENAI_MODEL           # Model (default: gpt-4o)
KB_DIR                 # Knowledge base path (default: kb/)
TERM_CWD               # Terminal working dir (default: .)
WE_LOCAL               # Run WE locally (0 = HTTP mode, 1 = local Python)
WE_HTTP                # WE server base URL (default: http://localhost:8080)
```

### Local vs HTTP Mode

**HTTP mode (default)**:
```bash
# Calls WE server
WE_LOCAL=0
WE_HTTP=http://localhost:8080
```

**Local mode**:
```bash
# Imports your WE Python module directly
WE_LOCAL=1
# (requires: pip install world-engine or similar)
```

---

## Examples

### 1. Search Docs with Citations

**Request**:
```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the architecture? Use my docs."
  }'
```

**Response**:
```json
{
  "ok": true,
  "reply": "Based on [1] docs/ARCHITECTURE.md#chunk0, the system has three layers: frontend (Next.js), backend (FastAPI), and rendering engine (C++). [2] PROJECT_OVERVIEW.md#chunk1 provides more detail...",
  "steps": 2
}
```

### 2. World Engine Reasoning

**Request**:
```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Encode this graph in World Engine: nodes=[User, World], edges=[(User,owns,World)]"
  }'
```

Agent will call `we_encode(...)` and return embeddings/narratives.

### 3. Safe Terminal Command

**User**: "Show Python version"

**Agent**: Suggests:
```
terminal_run(command="python --version", approved=false)
```

**You**: "Approved. Run it."

**Agent**: Re-calls with `approved=true`

**Response**: `3.11.0`

---

## Extending the Agent

### Add a New Tool

Edit `agent.py`:

```python
def _tools_spec(self):
    return [
        # ... existing tools ...
        {
            "type": "function",
            "function": {
                "name": "my_tool",
                "description": "Does X",
                "parameters": {...}
            }
        }
    ]

def _dispatch_tool(self, name, args):
    # ... existing ...
    if name == "my_tool":
        return my_custom_logic(args)
```

### Use a Different Model

```bash
export OPENAI_MODEL="gpt-4-turbo"
python app.py
```

Or in code:
```python
runtime = AgentRuntime(model="gpt-4-turbo")
```

---

## Troubleshooting

### "OPENAI_API_KEY not set"
Set it in your environment:

**Windows**:
```powershell
$env:OPENAI_API_KEY = "sk-..."
```

**macOS/Linux**:
```bash
export OPENAI_API_KEY="sk-..."
```

### "No docs found" or empty results
1. Check that `.md`/`.txt` files are in `kb/`
2. Call `GET /docs/rebuild` to reindex
3. Verify file encoding is UTF-8

### "WE server not responding"
1. Ensure WE server is running (if using HTTP mode)
2. Check `WE_HTTP` env var points to correct URL
3. Or switch to local mode: `WE_LOCAL=1`

### Terminal command blocked
The command is not in the allowlist. Edit `tools_terminal.py`:

```python
DEFAULT_ALLOWLIST = {
    "python", "npm", "git", "ls",  # existing
    "make", "cargo",  # add these
}
```

---

## Security Notes

✅ **API key server-side** (never in client code)
✅ **No shell execution** (safe argv parsing)
✅ **Allowlist-based commands** (no arbitrary executables)
✅ **Approval gate** (terminal commands require user OK)
✅ **Timeouts** (30s max per command)
✅ **cwd sandboxing** (commands run in project dir only)

---

## Recommended Usage

1. **For research**: Use `docs_search` to ground answers in your docs
2. **For narrative**: Use `we_encode` to generate stories from graph data
3. **For automation**: Use `terminal_run` with explicit approval
4. **For all three**: Chain them! (e.g., search docs → extract graph → encode → narrate)

---

## Next: Wire Your World Engine

Tell me:

1. **Mode**: Local (Python import) or HTTP?
2. **Input format**: What shape of payload does your WE expect?
3. **Output format**: z embeddings? Narrative text? Both?

Then I can add:
- **Graph extraction from docs** (entity detection → edges → WE encode)
- **Narrative generation** (WE output → story generation)
- **Caching** (memoize WE calls, avoid redundant computation)

---

**Status**: ✅ Ready to use
**Last Updated**: January 22, 2026
**License**: MIT
