"""Deterministic graph builder (schema_v1) - MVP

Produces a backward-compatible `graph_v1` payload and a `we_payload` ready for /we/encode.
No external models; uses simple heuristics and token-role mapping.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple, cast
import re
import uuid
from datetime import datetime, timezone

SCHEMA_VERSION = "graph_v1"

ROLE_VOCAB: List[str] = ["O", "AGENT", "VERB", "PATIENT", "LOCATION", "TIME", "ATTRIBUTE"]
ENTITY_TYPES: set[str] = {"agent", "person", "object", "location", "landmark", "event", "concept"}
RELATION_TYPES: set[str] = {"action", "located_at", "part_of", "owns", "related_to", "causes"}


@dataclass
class Node:
    id: str
    type: str
    label: str
    token_span: Tuple[int, int]
    chunk_id: str
    score: float = 1.0
    props: Dict[str, Any] = field(default_factory=lambda: cast(Dict[str, Any], {}))


@dataclass
class Edge:
    src: str
    tgt: str
    relation: str
    score: float = 1.0
    provenance: Dict[str, Any] = field(default_factory=lambda: cast(Dict[str, Any], {}))


def _simple_tokenize(text: str) -> List[str]:
    # whitespace + punctuation tokenizer (deterministic, simple)
    toks: List[str] = [t for t in re.findall(r"\w+|[^\w\s]", text) if t.strip()]
    return toks


def _find_entities(tokens: List[str]) -> List[Tuple[str, Tuple[int, int], str]]:
    # Heuristic entity extraction: consecutive Titlecase or pronouns/nouns
    entities: List[Tuple[str, Tuple[int, int], str]] = []
    i = 0
    while i < len(tokens):
        tok: str = tokens[i]
        # Titlecase sequences (proper nouns)
        if re.match(r"^[A-Z][a-z]", tok):
            j: int = i
            while j + 1 < len(tokens) and re.match(r"^[A-Z][a-z]", tokens[j + 1]):
                j += 1
            label: str = " ".join(tokens[i : j + 1])
            entities.append((label, (i, j), "entity"))
            i: int = j + 1
            continue
        # pronouns -> agent/person
        if tok.lower() in {"he", "she", "they", "we", "i", "you"}:
            entities.append((tok, (i, i), "person"))
            i += 1
            continue
        # simple noun heuristic: words ending with common noun suffixes
        if re.match(r"^[a-zA-Z]+(ion|ment|ness|ity|hood|ship)$", tok.lower()):
            entities.append((tok, (i, i), "concept"))
            i += 1
            continue
        i += 1
    return entities


def _find_relations(tokens: List[str], entities_spans: List[Tuple[int, int]]) -> List[Tuple[int, int, str]]:
    # Heuristic: verbs connecting nearby entities -> action relation
    relations: List[Tuple[int, int, str]] = []
    for ei, (s1, e1) in enumerate(entities_spans):
        for ej, (s2, e2) in enumerate(entities_spans):
            if ei == ej:
                continue
            # if entities are within 5 tokens, look for verb between
            if s1 < s2:
                start: int = e1 + 1
                end: int = s2 - 1
            else:
                start: int = e2 + 1
                end: int = s1 - 1
            if start <= end:
                between: List[str] = tokens[start : end + 1]
                for w: str in between:
                    wl: str = w.lower()
                    if re.match(r"^[a-zA-Z]+ing$", wl) or re.match(r"^[a-zA-Z]+ed$", wl) or wl in {"is", "are", "was", "were", "jumps", "jumped", "runs", "ran", "goes", "went", "gives", "gave"}:
                        relations.append((ei, ej, "action"))
                        break
    return relations


def build_graph_from_chunks(chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Convert retrieval chunks -> graph_v1 + we_payload.

    chunks: [{chunk_id, source, text}]
    """
    nodes: List[Node] = []
    edges: List[Edge] = []
    token_role_lists: List[List[int]] = []
    we_tokens: List[List[str]] = []
    we_lengths: List[int] = []
    citations: List[Dict[str, Any]] = []

    for chunk: Dict[str, Any] in chunks:
        chunk: Dict[str, Any] = cast(Dict[str, Any], chunk)
        text: str = cast(str, chunk.get("text") or chunk.get("content") or "")
        chunk_id: str = cast(str, chunk.get("chunk_id") or str(uuid.uuid4()))
        source: Any | None = chunk.get("source")
        toks: List[str] = _simple_tokenize(text)
        we_tokens.append(toks)
        we_lengths.append(len(toks))
        token_roles: List[int] = [0] * len(toks)  # default O

        ents: List[Tuple[str, Tuple[int, int], str]] = _find_entities(toks)
        spans: List[Tuple[int, int]] = []
        for label, (s, e), etype in ents:
            nid: str = f"n_{len(nodes)}"
            ntype: str = etype if etype in ENTITY_TYPES else "concept"
            nodes.append(Node(id=nid, type=ntype, label=label, token_span=(s, e), chunk_id=chunk_id))
            spans.append((s, e))
            # mark first token as AGENT/person heuristically
            # choose AGENT role for pronouns/persons, else ATTRIBUTE
            if etype in {"person", "entity"}:
                token_roles[s] = ROLE_VOCAB.index("AGENT")
            else:
                token_roles[s] = ROLE_VOCAB.index("ATTRIBUTE")

        rels: List[Tuple[int, int, str]] = _find_relations(toks, spans)
        for a_idx, b_idx, rel in rels:
            # map entity index to node id by offset within nodes list for this chunk
            # find corresponding node ids (simple nearest match)
            # In this MVP entities are appended in order, so derive indices accordingly
            base: int = len(nodes) - len(ents)
            src: str = nodes[base + a_idx].id
            tgt: str = nodes[base + b_idx].id
            edges.append(Edge(src=src, tgt=tgt, relation=rel))
            # mark the verb token as VERB if available
            _, e1 = spans[a_idx]
            s2, _ = spans[b_idx]
            if e1 + 1 <= s2 - 1:
                verb_idx: int = e1 + 1
                if verb_idx < len(token_roles):
                    token_roles[verb_idx] = ROLE_VOCAB.index("VERB")

        # citations: keep a short quote (first 120 chars)
        quote: str = text.strip()[:120]
        citations.append({"chunk_id": chunk_id, "source": source, "quote": quote})
        token_role_lists.append(token_roles)

    # build we_payload mapping: construct edge_index/edge_type by mapping node ids to indices in concatenated token list
    # For MVP we create a single example per chunk; nodes are global — map node id -> (chunk_idx, node_local_index)
    node_id_to_index: Dict[str, int] = {n.id: idx for idx, n in enumerate(nodes)}
    edge_index: List[List[int]] = []
    edge_type: List[int] = []
    relation_to_type: Dict[str, int] = {r: i for i, r in enumerate(sorted(RELATION_TYPES))}

    for ed: Edge in edges:
        src_idx: int = node_id_to_index[ed.src]
        tgt_idx: int = node_id_to_index[ed.tgt]
        edge_index.append([src_idx, tgt_idx])
        edge_type.append(relation_to_type.get(ed.relation, len(relation_to_type)))

    we_payload = {
        "tokens": we_tokens,
        "lengths": we_lengths,
        "edge_index": edge_index,
        "edge_type": edge_type,
        "token_role_ids": token_role_lists,
    }

    graph = {
        "schema_version": SCHEMA_VERSION,
        "nodes": [n.__dict__ for n: Node in nodes],
        "edges": [e.__dict__ for e: Edge in edges],
        "token_roles": {"role_vocab": ROLE_VOCAB, "roles": token_role_lists},
        "we_payload": we_payload,
        "citations": citations,
        "meta": {"generated_by": "graph_builder.m12", "timestamp": datetime.now(tz=timezone.utc).isoformat()},
    }

    return graph


def synthesize_we_payload(graph: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure a `we_payload` exists (synthesize if missing)."""
    if "we_payload" in graph:
        return graph["we_payload"]
    # Minimal synthesizer (not expected in MVP paths)
    toks = graph.get("tokens", [])
    return {"tokens": toks, "lengths": [len(t) for t in toks], "edge_index": [], "edge_type": [], "token_role_ids": []}
