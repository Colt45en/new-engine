from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason: str
    audit: Dict[str, Any]


CheckFn = Callable[[Dict[str, Any]], Tuple[bool, str, Dict[str, Any]]]


class PolicyRegistry:
    """
    Action-specific policy checks.

    Each action can have N checks. All must pass.
    Checks return:
      (ok, reason, audit_payload)
    """

    def __init__(self):
        self._checks: Dict[str, List[CheckFn]] = {}

    def register(self, action: str, check: CheckFn) -> None:
        self._checks.setdefault(action, []).append(check)

    def evaluate(self, action: str, ctx: Dict[str, Any]) -> PolicyDecision:
        checks = self._checks.get(action, [])
        audit: Dict[str, Any] = {"action": action, "checks": []}
        for i, fn in enumerate(checks):
            ok, reason, a = fn(ctx)
            audit["checks"].append({"i": i, "ok": ok, "reason": reason, "audit": a})
            if not ok:
                return PolicyDecision(False, reason, audit)
        return PolicyDecision(True, "allowed", audit)
