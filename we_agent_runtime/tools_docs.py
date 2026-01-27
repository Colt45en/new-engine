# tools_docs.py
from __future__ import annotations

import os
import re
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple, Any

import numpy as np

WORD_RE: re.Pattern[str] = re.compile(r"[a-zA-Z0-9_]+")


def _tokenize(text: str) -> List[str]:
    return [w.lower() for w in WORD_RE.findall(text)]


@dataclass
class Chunk:
    doc_id: str
    chunk_id: int
    text: str


class LocalKB:
    """
    Tiny TF-IDF + cosine retrieval over local kb/*.md|*.txt with stable citations.
    """

    def __init__(self, kb_dir: str = "kb", chunk_chars: int = 900, chunk_overlap: int = 120) -> None:
        self.kb_dir = Path(kb_dir)
        self.chunk_chars = int(chunk_chars)
        self.chunk_overlap = int(chunk_overlap)
        self.chunks: List[Chunk] = []
        self.vocab: Dict[str, int] = {}
        self.idf: np.ndarray | None = None
        self.X: np.ndarray | None = None  # [num_chunks, vocab_size]
        self._built = False

    def _load_files(self) -> List[Tuple[str, str]]:
        files: List[Path] = sorted(list(self.kb_dir.glob("**/*.md")) + list(self.kb_dir.glob("**/*.txt")))
        out = []
        for fp in files:
            try:
                out.append((fp.as_posix(), fp.read_text(encoding="utf-8", errors="ignore")))
            except Exception:
                continue
        return out

    def _chunk_text(self, doc_id: str, text: str) -> List[Chunk]:
        t: str = text.strip()
        if not t:
            return []
        chunks = []
        step: int = max(1, self.chunk_chars - self.chunk_overlap)
        i = 0
        cid = 0
        while i < len(t):
            piece: str = t[i : i + self.chunk_chars]
            chunks.append(Chunk(doc_id=doc_id, chunk_id=cid, text=piece))
            cid += 1
            i += step
        return chunks

    def build(self) -> None:
        docs: List[Tuple[str]] = self._load_files()
        self.chunks = []
        for doc_id, text in docs:
            self.chunks.extend(self._chunk_text(doc_id, text))

        # vocab + df
        df: Dict[str, int] = {}
        chunk_tokens: List[List[str]] = []
        for ch in self.chunks:
            toks: List[str] = _tokenize(ch.text)
            chunk_tokens.append(toks)
            seen: set[str] = set(toks)
            for w in seen:
                df[w] = df.get(w, 0) + 1

        vocab: Dict[str, int] = {w: i for i, w in enumerate(sorted(df.keys()))}
        N: int = max(1, len(self.chunks))
        idf: np.ndarray[Tuple[int], np.dtype[np.floating[np._32Bit]]] = np.zeros((len(vocab),), dtype=np.float32)
        for w, i in vocab.items():
            # smooth idf
            idf[i] = math.log((1 + N) / (1 + df[w])) + 1.0

        # tf-idf matrix
        X: np.ndarray[Tuple[int], np.dtype[np.floating[np._32Bit]]] = np.zeros((N, len(vocab)), dtype=np.float32)
        for r, toks in enumerate(chunk_tokens):
            if not toks:
                continue
            tf: Dict[int, int] = {}
            for w in toks:
                idx: int | None = vocab.get(w)
                if idx is not None:
                    tf[idx] = tf.get(idx, 0) + 1
            # l2-normalized tf-idf
            v: np.ndarray[Tuple[int], np.dtype[np.floating[np._32Bit]]] = np.zeros((len(vocab),), dtype=np.float32)
            for idx, cnt in tf.items():
                v[idx] = float(cnt) * idf[idx]
            nrm = float(np.linalg.norm(v) + 1e-8)
            X[r] = v / nrm

        self.vocab = vocab
        self.idf = idf
        self.X = X
        self._built = True

    def search(self, query: str, topk: int = 5) -> List[Dict[str, Any]]:
        if not self._built:
            self.build()
        assert self.X is not None and self.idf is not None

        toks: List[str] = _tokenize(query)
        tf: Dict[int, int] = {}
        for w in toks:
            idx: int | None = self.vocab.get(w)
            if idx is not None:
                tf[idx] = tf.get(idx, 0) + 1

        q: np.ndarray[Tuple[int], np.dtype[np.floating[np._32Bit]]] = np.zeros((len(self.vocab),), dtype=np.float32)
        for idx, cnt in tf.items():
            q[idx] = float(cnt) * self.idf[idx]
        q = q / (float(np.linalg.norm(q) + 1e-8))

        sims = self.X @ q  # cosine (because vectors normalized)
        if sims.size == 0:
            return []

        k: int = max(1, min(int(topk), sims.size))
        idxs: np.ndarray[Tuple[Any], np.dtype[np.signedinteger[np._32Bit | np._64Bit]]] = np.argpartition(-sims, k - 1)[:k]
        idxs: np.ndarray[Tuple[Any], np.dtype[np.signedinteger[np._32Bit | np._64Bit]]] = idxs[np.argsort(-sims[idxs])]

        results = []
        for rank, i in enumerate(idxs.tolist()):
            ch = self.chunks[i]
            snippet = ch.text.strip().replace("\n", " ")
            if len(snippet) > 260:
                snippet = snippet[:260] + "…"
            results.append(
                {
                    "rank": rank + 1,
                    "score": float(sims[i]),
                    "doc_id": ch.doc_id,
                    "chunk_id": ch.chunk_id,
                    "quote": snippet,
                    "text": ch.text,
                }
            )
        return results
