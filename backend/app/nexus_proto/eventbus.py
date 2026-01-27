from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Any, AsyncIterator, Dict, Optional, Tuple


@dataclass(frozen=True)
class BusEvent:
    id: int
    t: float
    type: str
    data: Dict[str, Any]


class EventBus:
    """
    Ordered event bus for the server layer.

    - runtime publishes events (sync)
    - server exposes them via SSE (async) using an internal queue
    - persistent ordering lives in SQLite events table; this bus is for live streaming
    """

    def __init__(self):
        self._q: "asyncio.Queue[BusEvent]" = asyncio.Queue(maxsize=5000)

    def publish(self, ev: BusEvent) -> None:
        # Non-blocking best-effort (prototype). If full, drop oldest by draining 1.
        try:
            self._q.put_nowait(ev)
        except asyncio.QueueFull:
            try:
                _ = self._q.get_nowait()
            except Exception:
                pass
            try:
                self._q.put_nowait(ev)
            except Exception:
                pass

    async def subscribe(self) -> AsyncIterator[BusEvent]:
        while True:
            ev = await self._q.get()
            yield ev

    @staticmethod
    def sse_format(ev: BusEvent) -> str:
        # id + event + data for SSE
        import json
        payload = json.dumps({"id": ev.id, "t": ev.t, "type": ev.type, "data": ev.data}, ensure_ascii=False)
        return f"id: {ev.id}\nevent: {ev.type}\ndata: {payload}\n\n"
