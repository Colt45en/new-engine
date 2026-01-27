from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any, List
from rapidfuzz import fuzz
from agent_core.models import EchoModel
from agent_core.tools import default_tools
from agent_core.agent import SimpleAgent


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    for line: str in path.read_text(encoding="utf-8").splitlines():
        line: str = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def main() -> None:
    agent = SimpleAgent(llm=EchoModel(), tools=default_tools())
    data: List[Dict[str, Any]] = load_jsonl(Path(__file__).parent / "dataset.jsonl")
    passed = 0
    report = []
    for row: Dict[str, Any] in data:
        out: str = agent.run(row["input"]).answer
        expect = row.get("expect_contains", "")
        ok: bool = expect.lower() in out.lower()
        score = fuzz.partial_ratio(expect.lower(), out.lower()) if expect else 100
        report.append({
            "id": row["id"],
            "ok": ok,
            "fuzzy_score": score,
            "expect_contains": expect,
            "output_preview": out[:240],
        })
        passed += int(ok)
    print(json.dumps({
        "total": len(data),
        "passed": passed,
        "pass_rate": passed / max(1, len(data)),
        "report": report,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
