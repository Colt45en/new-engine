# tools_docs.py
from __future__ import annotations

import re
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple, Any

import numpy as np

WORD_RE: re.Pattern[str] = re.compile(r"[a-zA-Z0-9_]+")

def _tokenize(text: str) -> List[str]:
    return [matched_word.lower() for matched_word in WORD_RE.findall(text)]

@dataclass
class Chunk:
    doc_id: str
    chunk_id: int
    text: str

class LocalKB:
    """
    Tiny TF-IDF + cosine retrieval over kb/*.md|*.txt with stable citations.
    """
    def __init__(self, kb_dir: str = "kb", chunk_chars: int = 900, chunk_overlap: int = 120) -> None:
        self.kb_dir = Path(kb_dir)
        self.chunk_chars = int(chunk_chars)
        self.chunk_overlap = int(chunk_overlap)
        self.chunks: List[Chunk] = []
        self.vocab: Dict[str, int] = {}
        self.idf: np.ndarray | None = None
        self.X: np.ndarray | None = None
        self._built = False

    def _load_files(self) -> List[Tuple[str, str]]:
        files: List[Path] = sorted(list(self.kb_dir.glob("**/*.md")) + list(self.kb_dir.glob("**/*.txt")))
        out = []
        for file_path in files:
            try:
                out.append((file_path.as_posix(), file_path.read_text(encoding="utf-8", errors="ignore")))
            except Exception:
                continue
        return out

    def _chunk_text(self, doc_id: str, text: str) -> List[Chunk]:
        stripped_text: str = text.strip()
        if not stripped_text:
            return []
        chunks = []
        step: int = max(1, self.chunk_chars - self.chunk_overlap)
        char_idx = 0
        chunk_count = 0
        while char_idx < len(stripped_text):
            piece: str = stripped_text[char_idx : char_idx + self.chunk_chars]
            chunks.append(Chunk(doc_id=doc_id, chunk_id=chunk_count, text=piece))
            chunk_count += 1
            char_idx += step
        return chunks

    def build(self) -> None:
        docs: List[Tuple[str]] = self._load_files()
        self.chunks = []
        for doc_id, text in docs:
            self.chunks.extend(self._chunk_text(doc_id, text))

        df: Dict[str, int] = {}
        chunk_tokens: List[List[str]] = []
        for chunk in self.chunks:
            toks: List[str] = _tokenize(chunk.text)
            chunk_tokens.append(toks)
            for word in set(toks):
                df[word] = df.get(word, 0) + 1

        vocab: Dict[str, int] = {word: idx for idx, word in enumerate(sorted(df.keys()))}
        num_chunks: int = max(1, len(self.chunks))
        idf: np.ndarray = np.zeros((len(vocab),), dtype=np.float32)
        for word, idx in vocab.items():
            idf[idx] = math.log((1 + num_chunks) / (1 + df[word])) + 1.0

        tfidf_matrix: np.ndarray = np.zeros((num_chunks, len(vocab)), dtype=np.float32)
        for row_idx, toks in enumerate(chunk_tokens):
            if not toks:
                continue
            term_freq: Dict[int, int] = {}
            for word in toks:
                vocab_idx: int | None = vocab.get(word)
                if vocab_idx is not None:
                    term_freq[vocab_idx] = term_freq.get(vocab_idx, 0) + 1
            vector: np.ndarray = np.zeros((len(vocab),), dtype=np.float32)
            for vocab_idx, cnt in term_freq.items():
                vector[vocab_idx] = float(cnt) * idf[vocab_idx]
            tfidf_matrix[row_idx] = vector / (float(np.linalg.norm(vector) + 1e-8))

        self.vocab = vocab
        self.idf = idf
        self.X = tfidf_matrix
        self._built = True

    def search(self, query: str, topk: int = 5) -> List[Dict[str, Any]]:
        if not self._built:
            self.build()
        assert self.X is not None and self.idf is not None

        toks: List[str] = _tokenize(query)
        term_freq: Dict[int, int] = {}
        for word in toks:
            vocab_idx: int | None = self.vocab.get(word)
            if vocab_idx is not None:
                term_freq[vocab_idx] = term_freq.get(vocab_idx, 0) + 1

        query_vector: np.ndarray = np.zeros((len(self.vocab),), dtype=np.float32)
        for vocab_idx, cnt in term_freq.items():
            query_vector[vocab_idx] = float(cnt) * self.idf[vocab_idx]
        query_vector = query_vector / (float(np.linalg.norm(query_vector) + 1e-8))

        if self.X.shape[0] == 0:
            return []
        similarities = self.X @ query_vector

        top_k: int = max(1, min(int(topk), similarities.size))
        top_idxs: np.ndarray[Tuple[Any], np.dtype[np.signedinteger[np._32Bit | np._64Bit]]] = np.argpartition(-similarities, top_k - 1)[:top_k]
        top_idxs: np.ndarray[Tuple[Any], np.dtype[np.signedinteger[np._32Bit | np._64Bit]]] = top_idxs[np.argsort(-similarities[top_idxs])]

        results = []
        for rank, chunk_idx in enumerate(top_idxs.tolist()):
            chunk = self.chunks[chunk_idx]
            snippet = chunk.text.strip().replace("\n", " ")
            if len(snippet) > 260:
                snippet = snippet[:260] + "…"
            results.append(
                {
                    "rank": rank + 1,
                    "score": float(similarities[chunk_idx]),
                    "doc_id": chunk.doc_id,
                    "chunk_id": chunk.chunk_id,
                    "quote": snippet,
                    "text": chunk.text,
                }
            )
        return results
