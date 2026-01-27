# WE Agent Runtime - Integration Guide

How to wire the agent runtime into your World Engine application.

## Option 1: Standalone Service (Recommended for MVP)

Run agent as separate microservice on port 8090.

### Setup

```bash
cd we_agent_runtime
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
python app.py
```

### From Frontend

Add agent client to `frontend/src/services/agentService.ts`:

```typescript
// src/services/agentService.ts
export interface AskResponse {
  ok: boolean;
  reply: string;
  steps: number;
  error?: string;
}

const AGENT_URL = process.env.REACT_APP_AGENT_URL || "http://localhost:8090";

export const agentService = {
  async ask(message: string): Promise<AskResponse> {
    const response = await fetch(`${AGENT_URL}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    return response.json();
  },
};
```

Add to frontend `.env`:
```
REACT_APP_AGENT_URL=http://localhost:8090
```

Use in React:
```tsx
// src/components/AgentChat.tsx
import { agentService } from "../services/agentService";

export function AgentChat() {
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAsk = async () => {
    setLoading(true);
    try {
      const result = await agentService.ask(message);
      setResponse(result.reply);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <textarea 
        value={message} 
        onChange={(e) => setMessage(e.target.value)} 
      />
      <button onClick={handleAsk} disabled={loading}>
        {loading ? "Thinking..." : "Ask Agent"}
      </button>
      {response && <p>{response}</p>}
    </div>
  );
}
```

---

## Option 2: Backend Proxy (Better for Production)

Call agent from backend, proxy to frontend via WebSocket.

### In Backend

Add endpoint to `backend/app/api/ai.py`:

```python
# backend/app/api/ai.py
from fastapi import APIRouter, HTTPException
import httpx

router = APIRouter(prefix="/ai", tags=["ai"])
AGENT_URL = "http://localhost:8090"  # or env var

@router.post("/ask")
async def ask_agent(message: str):
    """Proxy request to agent runtime."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{AGENT_URL}/ask",
                json={"message": message},
                timeout=60.0,
            )
            return response.json()
        except httpx.TimeoutError:
            raise HTTPException(status_code=504, detail="Agent timeout")
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail="Agent unavailable")

@router.get("/health")
async def agent_health():
    """Check if agent is available."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{AGENT_URL}/health", timeout=5.0)
            return response.json()
        except:
            return {"ok": False}
```

Include in main app:

```python
# backend/app/main.py
from app.api import ai  # Add this
app.include_router(ai.router)  # Add this
```

### From Frontend via Backend

```typescript
// frontend/src/services/agentService.ts
export const agentService = {
  async ask(message: string): Promise<AskResponse> {
    const response = await fetch(`/api/ai/ask?message=${encodeURIComponent(message)}`);
    return response.json();
  },
};
```

---

## Option 3: Embedded in Backend (Integrated)

Import agent directly into backend FastAPI.

### Setup

```bash
cd backend
pip install -r requirements.txt  # includes we_agent_runtime deps
pip install -e ../we_agent_runtime  # local install
```

### Create Backend Endpoint

```python
# backend/app/api/ai.py
import sys
from pathlib import Path

# Import agent runtime
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "we_agent_runtime"))
from agent import AgentRuntime
from tools_docs import LocalKB

# Global instances (singleton)
_runtime = None
_kb = None

def get_runtime() -> AgentRuntime:
    global _runtime
    if _runtime is None:
        _runtime = AgentRuntime()
    return _runtime

def get_kb() -> LocalKB:
    global _kb
    if _kb is None:
        from pathlib import Path
        _kb = LocalKB()
        kb_dir = Path(__file__).parent.parent.parent / "we_agent_runtime" / "kb"
        docs = list(kb_dir.glob("*.md")) + list(kb_dir.glob("*.txt"))
        if docs:
            _kb.build(docs)
    return _kb

@router.post("/ask")
async def ask_agent(message: str):
    """Call agent directly in process."""
    try:
        runtime = get_runtime()
        kb = get_kb()
        result = await runtime.run(message=message, kb=kb, max_steps=10)
        return {
            "ok": True,
            "reply": result.reply,
            "steps": result.steps,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "reply": ""}
```

**Pros**: No separate service, simpler deployment
**Cons**: Backend gets larger, agent blocks FastAPI event loop (mitigate with ThreadPoolExecutor)

---

## Option 4: WebSocket Real-time Agent

Stream agent responses to frontend via WebSocket.

```python
# backend/app/websockets/ws_handler.py
async def handle_agent_message(client_id: str, message: str, manager: ConnectionManager):
    """Stream agent response to client."""
    runtime = get_runtime()
    kb = get_kb()
    
    # Start with thinking message
    await manager.send_personal(client_id, {
        "type": "agent:thinking",
        "message": message,
        "step": 0,
    })
    
    # Run agent with step logging
    result = await runtime.run(
        message=message,
        kb=kb,
        max_steps=10,
    )
    
    # Send final response
    await manager.send_personal(client_id, {
        "type": "agent:response",
        "reply": result.reply,
        "steps": result.steps,
    })
```

Frontend:

```typescript
// frontend/src/services/websocketService.ts
on("agent:thinking", (data) => {
  console.log("Agent thinking:", data.message);
  setIsThinking(true);
});

on("agent:response", (data) => {
  console.log("Agent response:", data.reply);
  setResponse(data.reply);
  setIsThinking(false);
});

// Send request
send({
  type: "agent:ask",
  message: "What is the project structure?",
});
```

---

## Environment Variables

Set these before starting services:

```bash
# For both backend and agent runtime
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o"

# Optional
export WE_LOCAL=0
export WE_HTTP="http://localhost:8080"
```

---

## Testing Integration

### 1. Start Agent (if standalone)

```bash
cd we_agent_runtime
python app.py
# Output: Uvicorn running on http://0.0.0.0:8090
```

### 2. Start Backend

```bash
cd backend
python -m uvicorn app.main:app --reload
# Output: Uvicorn running on http://127.0.0.1:8000
```

### 3. Test Endpoint

```bash
curl -X POST http://localhost:8000/ai/ask \
  -d "message=What is the project?" \
  -H "Content-Type: application/json"
```

### 4. Start Frontend

```bash
cd frontend
npm run dev
# Output: http://localhost:3000
```

### 5. Use from UI

Open http://localhost:3000 → click "Agent Chat" → type question → get response

---

## Production Deployment

### Docker Compose (All Services)

```yaml
# docker-compose.yml
version: "3.9"
services:
  agent:
    build:
      context: ./we_agent_runtime
    environment:
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      OPENAI_MODEL: gpt-4o
    ports:
      - "8090:8090"
    volumes:
      - ./we_agent_runtime/kb:/app/kb

  backend:
    build:
      context: ./backend
    environment:
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      AGENT_URL: http://agent:8090
    ports:
      - "8000:8000"
    depends_on:
      - agent

  frontend:
    build:
      context: ./frontend
    environment:
      REACT_APP_API_URL: http://localhost:8000
      REACT_APP_AGENT_URL: http://localhost:8090
    ports:
      - "3000:3000"
    depends_on:
      - backend
```

Deploy:

```bash
docker-compose up --build
```

---

## Recommended Architecture (My Opinion)

**For MVP**: Option 1 (Standalone) + Option 2 (Backend Proxy)

```
Frontend (React) 
    ↓ (WebSocket for real-time)
Backend (FastAPI) 
    ↓ (HTTP proxy)
Agent Runtime (FastAPI)
    ↓ (calls tools)
    ├─ LocalKB (docs search)
    ├─ WE Server (graph reasoning)
    └─ Terminal (safe command exec)
```

**For Scale**: Option 4 (WebSocket) + Kubernetes

```
Frontend (SPA)
    ↓ (WebSocket over gRPC)
Backend (FastAPI, load balanced)
    ↓ (internal HTTP/gRPC)
Agent Pool (multiple instances, auto-scale)
    ↓ (shared KB cache, WE connection pool)
Shared Storage (docs, cache)
```

---

## Troubleshooting Integration

### "Agent URL not reachable"

- Check agent is running: `curl http://localhost:8090/health`
- Verify firewall allows port 8090
- Check `AGENT_URL` env var

### "Timeout calling agent"

- Agent might be slow (increase timeout to 60s)
- Check OpenAI API is reachable
- Look at agent logs

### "CORS error from frontend"

Agent listens on :8090, backend on :8000. Frontend must call backend proxy, not agent directly (or enable CORS).

In agent `app.py`, add CORS if needed:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in prod!
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Next Steps

1. **Pick an integration option** (recommended: Option 2)
2. **Set OPENAI_API_KEY**
3. **Start agent runtime**: `python app.py`
4. **Add backend endpoint**
5. **Wire frontend client**
6. **Test end-to-end**
7. **Add docs to `kb/` for better answers**
8. **Customize system prompt** as needed

See [README.md](README.md) for API details.

---

**Last Updated**: January 22, 2026
