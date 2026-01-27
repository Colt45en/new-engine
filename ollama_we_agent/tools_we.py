# tools_we.py
from __future__ import annotations

import json
from typing import Dict, Any
import requests

class WETwitter:
    def __init__(self, we_http_base: str = "http://localhost:8081") -> None:
        self.we_http_base: str = we_http_base.rstrip("/")

    def encode(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # expects your WE server to expose POST /we/encode
        url: str = f"{self.we_http_base}/we/encode"
        r: requests.Response = requests.post(url, json=payload, timeout=30)
        r.raise_for_status()
        return r.json()
