from __future__ import annotations

import json
import time
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional


@dataclass
class Event:
    t: float
    type: str
    data: Dict[str, Any]

    def to_json(self) -> str:
        return json.dumps({"t": self.t, "type": self.type, "data": self.data}, ensure_ascii=False)


class EventLogger:
    """
    Deterministic-friendly event logger.

    - If file_path is set: also writes JSONL.
    - Always retains a bounded in-memory ring for quick inspection.
    """

    def __init__(self, *, file_path: Optional[str] = None, max_events: int = 5000):
        self.file_path = file_path
        self.max_events = int(max_events)
        self._events: List[Event] = []

        if self.file_path:
            # create/overwrite on init (explicit behavior for prototype)
            with open(self.file_path, "w", encoding="utf-8") as _:
                pass

    def emit(self, event_type: str, **data: Any) -> Event:
        e = Event(t=time.time(), type=event_type, data=dict(data))
        self._events.append(e)
        if len(self._events) > self.max_events:
            self._events = self._events[-self.max_events:]

        if self.file_path:
            with open(self.file_path, "a", encoding="utf-8") as f:
                f.write(e.to_json() + "\n")
        return e

    def tail(self, n: int = 100) -> List[Dict[str, Any]]:
        n = max(0, int(n))
        return [{"t": e.t, "type": e.type, "data": e.data} for e in self._events[-n:]]

    def all(self) -> List[Dict[str, Any]]:
        return [{"t": e.t, "type": e.type, "data": e.data} for e in self._events]
