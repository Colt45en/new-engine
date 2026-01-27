from __future__ import annotations

import json
import random
import threading
import time
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from .gateway import compute_event_hash


@dataclass
class BuiltEvent:
    event: Dict[str, Any]


class ProofChainEmitter:
    """
    Deterministic proof-chain builder for GWP v1 events.

    Chain semantics:
      - seq starts at 1
      - prev_hash empty for first event (or 64 zeros)
      - proof.hash = sha256(canonical_event_dict)

    This emitter is safe to use inside a single process.
    """

    def __init__(self, *, stream_type: str, start_seq: int = 1, prev_hash: str = ""):
        self.stream_type = str(stream_type)
        self.seq = int(start_seq)
        self.prev_hash = str(prev_hash or "")

    def build(self, *, event_type: str, payload: Dict[str, Any], ts: Optional[float] = None) -> BuiltEvent:
        ts = float(ts if ts is not None else time.time())
        ev = {
            "stream_type": self.stream_type,
            "event_type": str(event_type),
            "ts": ts,
            "payload": payload,
            "proof": {"seq": int(self.seq), "prev_hash": self.prev_hash, "hash": ""},
        }
        h = compute_event_hash(ev)
        ev["proof"]["hash"] = h

        # advance chain
        self.prev_hash = h
        self.seq += 1
        return BuiltEvent(event=ev)


class GatewaySpooler:
    """
    Fire-and-forget spooler:
      - bounded queue
      - batch post
      - exponential backoff + jitter
      - drop-oldest when full
      - age-based drop before sending

    Uses only stdlib for portability.
    """

    def __init__(
        self,
        *,
        url: str = "http://127.0.0.1:8000/api/gateway",
        batch_size: int = 32,
        flush_interval_s: float = 0.25,
        max_queue: int = 5000,
        max_age_s: float = 60.0,
        backoff_base_s: float = 0.5,
        backoff_max_s: float = 10.0,
        seed: int = 12345,
        timeout_s: float = 10.0,
    ):
        self.url = str(url)
        self.batch_size = max(1, int(batch_size))
        self.flush_interval_s = float(flush_interval_s)
        self.max_queue = max(32, int(max_queue))
        self.max_age_s = float(max_age_s)
        self.backoff_base_s = float(backoff_base_s)
        self.backoff_max_s = float(backoff_max_s)
        self.timeout_s = float(timeout_s)
        self._rng = random.Random(int(seed))

        self._lock = threading.Lock()
        self._q: List[Tuple[float, Dict[str, Any]]] = []
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="GatewaySpooler", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def emit(self, ev: Dict[str, Any]) -> None:
        now = time.time()
        with self._lock:
            if len(self._q) >= self.max_queue:
                # drop oldest
                self._q.pop(0)
            self._q.append((now, ev))

    def _drain_batch(self) -> List[Dict[str, Any]]:
        now = time.time()
        batch: List[Dict[str, Any]] = []
        with self._lock:
            # drop too-old
            if self.max_age_s > 0:
                self._q = [(t, e) for (t, e) in self._q if (now - t) <= self.max_age_s]
            n = min(self.batch_size, len(self._q))
            for _ in range(n):
                t, e = self._q.pop(0)
                batch.append(e)
        return batch

    def _post(self, payload: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                self.url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                if 200 <= resp.status < 300:
                    return True, body
                return False, f"http {resp.status}: {body}"
        except Exception as e:
            return False, str(e)

    def _run(self) -> None:
        backoff = 0.0
        while not self._stop.is_set():
            batch = self._drain_batch()
            if not batch:
                time.sleep(self.flush_interval_s)
                continue

            payload = {"batch": batch, "sent_ts": time.time()}
            ok, _ = self._post(payload)
            if ok:
                backoff = 0.0
                continue

            # failed: requeue at front (best-effort)
            with self._lock:
                # put back at front maintaining order
                now = time.time()
                for ev in reversed(batch):
                    self._q.insert(0, (now, ev))

            # backoff with jitter
            if backoff <= 0:
                backoff = self.backoff_base_s
            else:
                backoff = min(self.backoff_max_s, backoff * 2.0)
            jitter = self._rng.random() * 0.25 * backoff
            time.sleep(backoff + jitter)
