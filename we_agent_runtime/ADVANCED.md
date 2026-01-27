# WE Agent Runtime - Advanced Configuration

How to customize the agent runtime for your specific use cases.

## System Prompt Customization

The agent's behavior is controlled by its system prompt. You can override it per-request.

### Default System Prompt

```python
DEFAULT_SYSTEM = """You are an AI assistant for the World Engine IDE.
You have access to tools:
- docs_search: Search local project documentation
- we_encode: Encode graphs with World Engine
- terminal_run: Execute safe terminal commands

Use these tools to answer questions and help users.
Always cite documentation sources in your responses using [1] SourceFile.md#chunkX format.
Be helpful, precise, and safe."""
```

### Custom System Prompt (Per Request)

```bash
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Generate a story about a knight",
    "system_prompt": "You are a creative writer specializing in fantasy narratives. Use World Engine to encode character graphs and generate immersive stories."
  }'
```

### Common Customizations

#### 1. Narrative Generation

```python
system_prompt = """You are a master storyteller using World Engine.
When asked to write stories or narratives:
1. Extract character/world entities
2. Call we_encode with the entity graph
3. Use WE embeddings to enrich the narrative
4. Generate immersive, consistent stories

Always cite [1] your docs for world-building consistency."""
```

#### 2. Code Generation

```python
system_prompt = """You are a Python/TypeScript expert for World Engine development.
When asked to write code:
1. Search docs for API examples
2. Generate code matching the project's patterns
3. Suggest terminal commands to test
4. Provide setup instructions

Cite [1] ARCHITECTURE.md for design patterns."""
```

#### 3. Documentation Assistant

```python
system_prompt = """You are a technical writer for World Engine.
When asked about the project:
1. Search all documentation
2. Summarize with detailed citations
3. Identify gaps and suggest improvements
4. Use bullet points for clarity

Always cite [1] multiple sources to avoid hallucination."""
```

---

## Model Selection

### Change Default Model

```bash
export OPENAI_MODEL="gpt-4-turbo"  # instead of gpt-4o
python app.py
```

### Use Different Model Per Request

Modify `app.py` to accept `model` param:

```python
@app.post("/ask")
async def ask(request: AskRequest):
    # ... validation ...
    
    # Use custom model from request, or default
    model = request.model or os.getenv("OPENAI_MODEL", "gpt-4o")
    
    runtime = AgentRuntime(model=model)
    response = await runtime.run(
        message=request.message,
        system_prompt=request.system_prompt,
        kb=_kb,
        max_steps=request.max_steps,
    )
    return response
```

Add to Pydantic model:

```python
class AskRequest(BaseModel):
    message: str
    system_prompt: Optional[str] = None
    model: Optional[str] = None  # New
    max_steps: int = 10
```

### Model Recommendations

| Task | Model | Cost | Speed |
|------|-------|------|-------|
| Narratives | gpt-4o | $$ | Fast |
| Code gen | gpt-4-turbo | $$$ | Medium |
| QA / search | gpt-4o-mini | $ | Very fast |
| Long context | gpt-4-turbo | $$$ | Slow |

---

## Tool Customization

### Add New Tool: Graph Builder

Example: Create a tool that automatically extracts entities from text and builds WE graphs.

```python
# tools_graph.py
import json
from typing import Any, Dict

class GraphBuilder:
    """Extract entities/relationships from text and build WE graph."""
    
    def extract(self, text: str) -> Dict[str, Any]:
        """Simple entity extraction (use NER library for production)."""
        # Placeholder: Would use spaCy or similar
        return {
            "entities": [
                {"id": "e1", "name": "Hero", "type": "character"},
                {"id": "e2", "name": "Quest", "type": "objective"},
            ],
            "relationships": [
                {"from": "e1", "to": "e2", "type": "pursues"},
            ],
        }

# In agent.py, add to _tools_spec():
{
    "type": "function",
    "function": {
        "name": "graph_build",
        "description": "Extract entities and relationships from text, return as World Engine graph",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text to extract entities from"
                }
            },
            "required": ["text"]
        }
    }
}

# In _dispatch_tool():
if name == "graph_build":
    builder = GraphBuilder()
    graph = builder.extract(args["text"])
    return {"ok": True, "graph": graph}
```

Then agent can use it:

```
User: "Turn this story into a World Engine graph: ..."
Agent: Calls graph_build() → sends to we_encode() → returns embeddings
```

### Add New Tool: Web Search

For external information retrieval:

```python
# tools_web.py
import httpx
from duckduckgo_search import DDGS

class WebSearch:
    async def search(self, query: str, num_results: int = 5) -> list:
        """Search the web (DuckDuckGo, no API key needed)."""
        ddgs = DDGS()
        results = ddgs.text(query, max_results=num_results)
        return [
            {"title": r["title"], "body": r["body"], "href": r["href"]}
            for r in results
        ]

# In agent.py, add to _tools_spec():
{
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "Search the web for information",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "num_results": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        }
    }
}

# In _dispatch_tool():
if name == "web_search":
    ws = WebSearch()
    results = await ws.search(args["query"], args.get("num_results", 5))
    return {"ok": True, "results": results}
```

---

## Knowledge Base Advanced

### Build KB from Docs

```python
# In app.py
from pathlib import Path

KB = LocalKB()

@app.on_event("startup")
async def startup():
    """Build KB on server start."""
    kb_dir = Path("kb")
    docs = list(kb_dir.glob("*.md")) + list(kb_dir.glob("*.txt"))
    if docs:
        print(f"Building KB from {len(docs)} docs...")
        KB.build(docs)
        print(f"✅ KB ready")
```

### Custom Chunking Strategy

```python
# Modify tools_docs.py LocalKB._tokenize()

def _tokenize(self, text: str, chunk_size: int = 1200, overlap: int = 150):
    """Custom chunking for technical docs.
    - Preserve code blocks
    - Keep sections intact
    - Increase chunk size for large docs
    """
    chunks = []
    current = ""
    
    lines = text.split("\n")
    in_code = False
    
    for line in lines:
        if line.startswith("```"):
            in_code = not in_code
        
        current += line + "\n"
        
        # Break on section headers unless in code
        if line.startswith("#") and not in_code and len(current) > chunk_size:
            chunks.append(current)
            current = line + "\n"  # overlap: repeat header
    
    if current:
        chunks.append(current)
    
    return chunks
```

### Hybrid Retrieval (KB + Web)

```python
# In agent.py, modify system prompt to encourage both:

DEFAULT_SYSTEM = """You have access to local docs and the web.
For questions about World Engine: Use docs_search (fast, accurate).
For external info: Use web_search (current, diverse).
Combine both for best answers.
"""
```

---

## Approval Workflows

### Require Approval for All Tools

```python
# tools_terminal.py - Extend to all tools

class ApprovalRequired(Exception):
    """Raised when tool needs explicit approval."""
    def __init__(self, tool: str, args: dict):
        self.tool = tool
        self.args = args

class SafeTerminal(TerminalTool):
    async def run_with_approval(self, command: str) -> dict:
        """Require explicit approval via HTTP endpoint."""
        # Generate approval code
        approval_code = hashlib.sha256(
            (command + time.time()).encode()
        ).hexdigest()[:8]
        
        # Store pending approval
        _pending_approvals[approval_code] = {
            "command": command,
            "timestamp": time.time(),
        }
        
        # Return approval request
        return {
            "status": "approval_required",
            "approval_code": approval_code,
            "command": command,
            "please_visit": f"http://localhost:8090/approve/{approval_code}",
        }

# In app.py, add approval endpoint:

@app.get("/approve/{code}")
async def approve_command(code: str):
    """Web UI for approving commands."""
    if code not in _pending_approvals:
        return {"error": "Invalid approval code"}
    
    pending = _pending_approvals[code]
    return {
        "command": pending["command"],
        "approve_url": f"/approve/{code}/yes",
        "reject_url": f"/approve/{code}/no",
    }
```

### Logging & Audit Trail

```python
# Create audit.py

import json
from datetime import datetime
from pathlib import Path

class AuditLog:
    def __init__(self, log_file: Path = Path("audit.log")):
        self.log_file = log_file
    
    def log_request(self, message: str, user: str = "api"):
        self._write({
            "type": "request",
            "timestamp": datetime.now().isoformat(),
            "user": user,
            "message": message,
        })
    
    def log_tool_call(self, tool: str, args: dict, result: dict):
        self._write({
            "type": "tool_call",
            "timestamp": datetime.now().isoformat(),
            "tool": tool,
            "args": args,
            "result": result,
        })
    
    def _write(self, entry: dict):
        with open(self.log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

# Use in agent.py:
audit = AuditLog()

def _dispatch_tool(self, name, args):
    result = ...
    audit.log_tool_call(name, args, result)
    return result
```

---

## Performance Tuning

### Caching

```python
# tools_docs.py

from functools import lru_cache

class LocalKB:
    def __init__(self):
        self.chunks = []
        self._cache = {}  # query → results
    
    @lru_cache(maxsize=128)
    def search(self, query: str, topk: int = 5):
        """Cache search results."""
        cache_key = (query, topk)
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # ... perform search ...
        results = ...
        self._cache[cache_key] = results
        return results
```

### Batch Requests

```python
# app.py

@app.post("/ask/batch")
async def ask_batch(requests: list[AskRequest]):
    """Process multiple queries in parallel."""
    tasks = [
        asyncio.create_task(ask(req))
        for req in requests
    ]
    results = await asyncio.gather(*tasks)
    return {"results": results}
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/ask")
@limiter.limit("30/minute")
async def ask(request: Request, ask_req: AskRequest):
    """Max 30 requests per minute per IP."""
    ...
```

---

## Monitoring & Observability

### Structured Logging

```python
# In app.py

import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
        })

logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)

# Use:
logger.info("Agent running", extra={"message": msg, "steps": 3})
```

### Prometheus Metrics

```python
# metrics.py

from prometheus_client import Counter, Histogram, generate_latest

request_count = Counter(
    "agent_requests_total",
    "Total requests",
    ["status"]
)

request_duration = Histogram(
    "agent_request_duration_seconds",
    "Request duration"
)

tool_calls = Counter(
    "agent_tool_calls_total",
    "Total tool calls",
    ["tool", "success"]
)

# In app.py:

@app.get("/metrics")
async def metrics():
    return generate_latest()
```

---

## Testing

### Unit Test Agent

```python
# test_agent.py

import pytest
from agent import AgentRuntime
from tools_docs import LocalKB

@pytest.fixture
def agent():
    return AgentRuntime(model="gpt-4o-mini")  # Use cheap model for tests

@pytest.fixture
def kb():
    kb = LocalKB()
    kb.build([Path("test_docs/sample.md")])
    return kb

@pytest.mark.asyncio
async def test_agent_search(agent, kb):
    """Test agent can search docs."""
    response = await agent.run(
        message="Search docs for FastAPI",
        kb=kb,
        max_steps=3
    )
    assert response.ok
    assert "FastAPI" in response.reply.lower()

@pytest.mark.asyncio
async def test_agent_terminal_approval(agent):
    """Test terminal requires approval."""
    response = await agent.run(
        message="Run 'python --version'",
        kb=LocalKB(),
        max_steps=5
    )
    # Should not execute without approval
    assert "python --version" not in response.reply or "approved=false" in response.reply
```

---

## Production Checklist

- [ ] API key set in environment (not in code)
- [ ] CORS restricted to known domains
- [ ] Rate limiting enabled
- [ ] Request timeout set (60s)
- [ ] KB populated with docs
- [ ] Audit logging enabled
- [ ] Monitoring/metrics configured
- [ ] Error handlers cover edge cases
- [ ] Terminal allowlist reviewed
- [ ] Approval workflow implemented for sensitive ops
- [ ] Tests passing (unit + integration)
- [ ] Docker image built and tested
- [ ] Environment variables documented
- [ ] Security headers added (HTTPS, CSP, etc.)
- [ ] Load testing done (concurrent requests)

---

**Next**: Pick your customizations, implement, test, deploy.

See [INTEGRATION.md](INTEGRATION.md) for deployment options.
