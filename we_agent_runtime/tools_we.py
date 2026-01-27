# tools_we.py
from __future__ import annotations

import os
import json
from typing import Dict, Any, Optional

import urllib.request


class WETwitter:
    """
    WE tool wrapper. Choose either:
      - local_mode=True: import and run Python WE code directly
      - local_mode=False: call WE server over HTTP
    """

    def __init__(self, local_mode: bool = False, we_http_base: str = "http://localhost:8080") -> None:
        self.local_mode = bool(local_mode)
        self.we_http_base: str = we_http_base.rstrip("/")

    def encode(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self.local_mode:
            # Example local hook (you will adapt to your package names)
            try:
                from world_engine.world_engine_tg_gat import WorldEngineTG_GAT  # type: ignore
                import torch

                model = WorldEngineTG_GAT(
                    vocab_size=payload.get("vocab_size", 1000),
                    d_model=payload.get("d_model", 128),
                    k_feats=payload.get("k_feats", 12),
                    n_pos=payload.get("n_pos", 32),
                    n_rels=payload.get("n_rels", 8),
                )
                model.eval()

                tok = torch.tensor(payload["tok_ids"], dtype=torch.long)
                pos = torch.tensor(payload["pos_ids"], dtype=torch.long)
                feat = torch.tensor(payload["feat_rows"], dtype=torch.float32)
                lengths = torch.tensor(payload["lengths"], dtype=torch.long)
                ei = torch.tensor(payload.get("edge_index", [[0],[0]]), dtype=torch.long)
                et = torch.tensor(payload.get("edge_type", [0]), dtype=torch.long)

                with torch.no_grad():
                    out = model(tok, pos, feat, lengths, ei, et)
                return {
                    "z": out["z"].tolist(),
                    "feat_hat": out["feat_hat"].tolist(),
                    "role_logits": out["role_logits"].tolist(),
                    "mask": out["mask"].tolist(),
                }
            except ImportError:
                return {
                    "ok": False,
                    "error": "local_we_not_available",
                    "message": "WorldEngine module not installed. Use HTTP mode or install it."
                }

        # HTTP mode
        try:
            url: str = f"{self.we_http_base}/we/encode"
            data: bytes = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            return {
                "ok": False,
                "error": "http_call_failed",
                "message": str(e)
            }
