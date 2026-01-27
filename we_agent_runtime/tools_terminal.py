# tools_terminal.py
from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional


DEFAULT_ALLOWLIST: set[str] = {
    "python",
    "python3",
    "pip",
    "pip3",
    "node",
    "npm",
    "pnpm",
    "git",
    "ls",
    "dir",
    "cat",
    "type",
    "echo",
}


class TerminalTool:
    def __init__(self, cwd: str = ".", allowlist: Optional[set[str]] = None, timeout_s: int = 30) -> None:
        self.cwd: Path = Path(cwd).resolve()
        self.allowlist: set[str] = allowlist or set(DEFAULT_ALLOWLIST)
        self.timeout_s = int(timeout_s)

    def run(self, command: str, approved: bool = False) -> Dict[str, Any]:
        """
        Execute a single command safely (no shell).
        Requires explicit approval from the user for each call.
        """
        if not approved:
            return {
                "ok": False,
                "error": "approval_required",
                "message": "This command requires explicit user approval. Re-run with approved=true.",
            }

        # Parse into argv safely
        argv: List[str] = shlex.split(command, posix=os.name != "nt")
        if not argv:
            return {"ok": False, "error": "empty_command"}

        exe: str = argv[0]
        if exe not in self.allowlist:
            return {
                "ok": False,
                "error": "command_not_allowed",
                "message": f"'{exe}' is not in allowlist.",
                "allowlist": sorted(self.allowlist),
            }

        try:
            p: subprocess.CompletedProcess[str] = subprocess.run(
                argv,
                cwd=str(self.cwd),
                capture_output=True,
                text=True,
                timeout=self.timeout_s,
                shell=False,
            )
            return {
                "ok": True,
                "command": argv,
                "returncode": p.returncode,
                "stdout": p.stdout[-8000:],  # cap output
                "stderr": p.stderr[-8000:],
            }
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "timeout", "message": f"Timed out after {self.timeout_s}s"}
        except Exception as e:
            return {"ok": False, "error": "exec_failed", "message": str(e)}
