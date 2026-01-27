# Architecture Diagram & Flow

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                  Your Application                            │
│         (Frontend / Backend / CLI / Whatever)                │
└─────────────────────────────────────────────────────────────┘
                            │
                   HTTP POST /ask
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Ollama Agent Runtime                         │
│              (FastAPI on port 8090)                          │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ app.py                                              │   │
│  │ - /ask endpoint                                     │   │
│  │ - /health endpoint                                  │   │
│  │ - Request validation (Pydantic)                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                          │                                   │
│                          ▼                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ agent.py (OllamaAgent)                              │   │
│  │ - Tool calling loop                                 │   │
│  │ - Message management                                │   │
│  │ - Dispatch to tools                                 │   │
│  └─────────────────────────────────────────────────────┘   │
│                          │                                   │
│         ┌────────────────┼────────────────┐                 │
│         │                │                │                 │
│         ▼                ▼                ▼                 │
│  ┌────────────┐   ┌────────────┐   ┌────────────┐         │
│  │ tools_docs │   │ tools_we   │   │ tools_term │         │
│  │ (LocalKB)  │   │ (WETwitter)│   │ (Terminal) │         │
│  └────────────┘   └────────────┘   └────────────┘         │
│         │                │                │                 │
└─────────┼────────────────┼────────────────┼─────────────────┘
          │                │                │
          │ TF-IDF search  │ HTTP POST      │ subprocess.run
          │                │                │
          ▼                ▼                ▼
     ┌─────────┐   ┌───────────────┐   ┌──────────────┐
     │  kb/    │   │ WE Server     │   │ Your Machine │
     │ *.md    │   │ (port 8081)   │   │ Terminal     │
     │ *.txt   │   │ /we/encode    │   │ (approved)   │
     └─────────┘   └───────────────┘   └──────────────┘

Also talks to:
            │
            ▼
     ┌────────────────┐
     │ Ollama Server  │
     │ (port 11434)   │
     │ /api/chat      │
     │ With tools     │
     └────────────────┘
            │
            ▼
     ┌────────────────┐
     │ Local LLM      │
     │ (qwen3, etc.)  │
     │ On your GPU    │
     └────────────────┘
```

## Request → Response Flow

### 1. User Sends Request

```
POST http://localhost:8090/ask
{
  "message": "Search docs for FastAPI and show me how to optimize",
  "system_prompt": "(optional custom system message)",
  "max_steps": 10
}
```

### 2. Agent Loop Starts (agent.py:run())

```
Step 1: Build messages
  ├─ System prompt
  └─ User message

Step 2: Call Ollama with tools
  └─ POST http://localhost:11434/api/chat
     {
       "model": "qwen3",
       "messages": [...],
       "tools": [docs_search, we_encode, terminal_run]
     }

Step 3: Ollama returns response with tool_calls
  └─ {
       "message": {
         "role": "assistant",
         "content": "I'll search your docs...",
         "tool_calls": [
           {
             "function": {
               "name": "docs_search",
               "arguments": {"query": "FastAPI optimization", "topk": 5}
             }
           }
         ]
       }
     }

Step 4: Dispatch tool
  └─ tools_docs.search("FastAPI optimization", topk=5)
     Returns: [
       {
         "rank": 1,
         "score": 0.95,
         "citation": "[1] README.md#chunk0",
         "quote": "Use async routes for FastAPI...",
         "doc_id": "README.md",
         "chunk_id": 0
       },
       ...
     ]

Step 5: Add tool result to messages
  └─ messages.append({
       "role": "tool",
       "tool_name": "docs_search",
       "content": "{\"hits\": [...]}"
     })

Step 6: Check if more tool calls needed
  └─ If yes: repeat Step 2-5
  └─ If no: return final response
```

### 3. Agent Returns Response

```
{
  "ok": true,
  "reply": "Based on [1] README.md#chunk0, FastAPI optimization includes: 1. Use async routes... 2. Enable connection pooling... 3. Cache responses...",
  "steps": 2
}
```

### 4. Response Sent to User

```
HTTP 200 OK
{
  "ok": true,
  "reply": "Based on [1] README.md#chunk0...",
  "steps": 2
}
```

## Tool Dispatch Matrix

```
┌──────────────────────────────────────────────────────────────┐
│ Tool Name: docs_search                                       │
├──────────────────────────────────────────────────────────────┤
│ Input: {"query": "...", "topk": 5}                           │
│ Process: TF-IDF search over kb/*.md|*.txt                    │
│ Output: {"hits": [{"rank", "score", "citation", "quote"...} │
│ Used for: Grounding answers in documentation                │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ Tool Name: we_encode                                         │
├──────────────────────────────────────────────────────────────┤
│ Input: {"payload": {your WE structure}}                      │
│ Process: POST http://localhost:8081/we/encode               │
│ Output: {"ok": true, "out": {...}}                          │
│ Used for: Graph reasoning, narrative generation             │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ Tool Name: terminal_run                                      │
├──────────────────────────────────────────────────────────────┤
│ Input: {"command": "python --version", "approved": false}   │
│ Process: Check allowlist, require approval, subprocess.run  │
│ Output: {"ok": bool, "stdout": "...", "stderr": "..."}      │
│ Used for: Safe terminal access (approval gated)             │
└──────────────────────────────────────────────────────────────┘
```

## Decision Tree: What Happens on Each Call?

```
User asks: "What is in my docs?"
│
├─ Model thinks: "I should search docs"
├─ Calls: docs_search(query="What is in my docs")
├─ Gets results with citations
├─ No more tools needed
└─ Returns: "[1] doc.md#chunk1 - ..."

───────────────────────────────────────

User asks: "Generate a story about a hero using WE"
│
├─ Model thinks: "I need to extract entities, then encode with WE"
├─ Calls: docs_search(query="hero character")  [optional, if there's lore]
├─ Extracts: {nodes: [...], edges: [...]}
├─ Calls: we_encode({nodes, edges})
├─ Gets: {embeddings: [...], narrative: "..."}
└─ Returns: "The hero's journey: ..."

───────────────────────────────────────

User asks: "Run python --version"
│
├─ Model thinks: "I should run a command, but need approval"
├─ Calls: terminal_run(command="python --version", approved=false)
├─ Gets: {error: "approval_required"}
├─ Suggests to user: "Approve: python --version?"
├─ (User says yes)
├─ Calls: terminal_run(command="python --version", approved=true)
├─ Gets: {stdout: "Python 3.11.0", returncode: 0}
└─ Returns: "Python 3.11.0"
```

## Data Structures

### Request

```python
class AskRequest:
    message: str                      # User query
    system_prompt: str = DEFAULT      # Override system prompt (optional)
    max_steps: int = 10               # Max tool-calling iterations
```

### Response

```python
{
    "ok": true,                       # Success?
    "reply": "...",                   # Final text response
    "steps": 3                        # Number of iterations
}
# or
{
    "ok": false,                      # Error
    "error": "..."                    # Error message
}
```

### Tool Call (from Ollama)

```python
{
    "function": {
        "name": "docs_search",
        "arguments": {
            "query": "...",
            "topk": 5
        }
    }
}
```

### Tool Result (to Ollama)

```python
{
    "role": "tool",
    "tool_name": "docs_search",
    "content": "{\"hits\": [...]}"    # JSON string
}
```

## State Machine: Agent Loop

```
START
  │
  ├─ messages = [system, user]
  │
  ├─ for step in range(max_steps):
  │   │
  │   ├─ resp = call_ollama(messages, tools)
  │   │
  │   ├─ tool_calls = resp.get("tool_calls", [])
  │   │
  │   ├─ if tool_calls:
  │   │ │
  │   │ ├─ for each tool_call:
  │   │ │ │
  │   │ │ ├─ result = dispatch(tool_call)
  │   │ │ │
  │   │ │ └─ messages.append(tool_result)
  │   │ │
  │   │ └─ continue  # Loop again
  │   │
  │   └─ else:
  │     │
  │     └─ return final_response  # Done!
  │
  └─ if max_steps exceeded:
      └─ return error
END
```

## Deployment Architecture

### Single Machine

```
┌─ Ollama (port 11434)
│  └─ qwen3 LLM
│
├─ Ollama Agent (port 8090)
│  ├─ app.py
│  ├─ agent.py
│  └─ tools_docs.py, tools_we.py, tools_terminal.py
│
├─ KB (kb/*.md)
│
└─ WE Server (port 8081)  [optional, can be separate]
   └─ /we/encode endpoint
```

### Multiple Services (Docker Compose)

```
┌─ ollama_service:11434
├─ agent_service:8090
│  └─ depends_on: ollama_service
├─ we_service:8081
│  └─ depends_on: none
└─ frontend:3000
   └─ calls: agent_service:8090
```

---

Now you understand the full flow! See [README.md](README.md) for more details. 🚀
