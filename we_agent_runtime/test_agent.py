#!/usr/bin/env python3
"""
Quick test script for WE Agent Runtime.

Usage:
    python test_agent.py "What is the project structure?"
    python test_agent.py "Search docs for FastAPI"
    python test_agent.py "Show Python version" --approve
"""

import asyncio
import json
import sys
import os
from pathlib import Path

from we_agent_runtime.agent import _dispatch_tool
from typing import Dict

# Add parent dir to path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from agent import AgentRuntime
from tools_docs import LocalKB


async def main() -> None:
    # Check API key
    api_key: str | None = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not set. Set it first:")
        print()
        print("  Windows (PowerShell):  $env:OPENAI_API_KEY = 'sk-...'")
        print("  macOS/Linux:           export OPENAI_API_KEY='sk-...'")
        print()
        sys.exit(1)

    # Parse args
    message: str = sys.argv[1] if len(sys.argv) > 1 else "What is this project?"
    approve_terminal: bool = "--approve" in sys.argv

    print(f"🤖 Agent Runtime Test")
    print(f"📝 Message: {message}")
    print(f"⏰ Terminal approval: {approve_terminal}")
    print()

    # Build KB
    kb_dir: Path = Path(__file__).parent / "kb"
    kb = LocalKB()
    
    print(f"📚 Loading knowledge base from {kb_dir}...")
    docs: list[Path] = list(kb_dir.glob("*.md")) + list(kb_dir.glob("*.txt"))
    
    if docs:
        for doc in docs:
            print(f"   - {doc.name}")
        kb.build(docs)
        print(f"✅ Indexed {len(docs)} docs")
    else:
        print(f"⚠️  No docs found in {kb_dir}")
    
    print()

    # Create agent
    runtime = AgentRuntime()

    # Monkey-patch terminal tool approval for testing
    original_terminal_run: Callable[..., Dict[str, Any]] = runtime._dispatch_tool

    def dispatch_with_approval(tool_name, args) -> Dict[str, Any]:
        if tool_name == "terminal_run" and not approve_terminal:
            # Pretend we asked and user approved (for testing)
            args["approved"] = True
        return original_terminal_run(tool_name, args)

    if approve_terminal:
        runtime._dispatch_tool = dispatch_with_approval

    # Run agent
    print(f"🚀 Running agent...")
    print("-" * 60)
    
    try:
        response = await runtime.run(
            message=message,
            kb=kb,
            max_steps=5
        )
        
        print("-" * 60)
        print()
        print(f"✅ Agent Response:")
        print()
        print(response.reply)
        print()
        print(f"📊 Steps: {response.steps}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
