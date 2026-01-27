from fastapi.testclient import TestClient
from httpx import Response
from httpx import Response
from httpx import Response
from app.main import app

client = TestClient(app)


def test_build_graph_basic() -> None:
    chunks: list[dict[str, str]] = [
        {"chunk_id": "c1", "source": "kb/doc.md", "text": "The wolf jumps over the stone near the old oak."},
    ]

    resp: Response = client.post("/api/graph/build", json={"chunks": chunks})
    assert resp.status_code == 200, resp.text
    graph = resp.json()
    assert graph.get("schema_version") == "graph_v1"
    assert "nodes" in graph and isinstance(graph["nodes"], list)
    assert "edges" in graph and isinstance(graph["edges"], list)
    assert "we_payload" in graph
    wp = graph["we_payload"]
    assert "tokens" in wp and isinstance(wp["tokens"], list)
    assert "token_role_ids" in wp


def test_we_encode_from_graph_returns_we_payload() -> None:
    chunks: list[dict[str, str]] = [
        {"chunk_id": "c2", "source": "kb/doc2.md", "text": "A traveler found a hidden cave behind the waterfall."},
    ]
    resp: Response = client.post("/api/graph/build", json={"chunks": chunks})
    assert resp.status_code == 200
    graph = resp.json()

    resp2: Response = client.post("/api/graph/we/encode-from-graph", json={"graph": graph})
    assert resp2.status_code == 200
    out = resp2.json()
    assert "we_payload" in out
    assert isinstance(out["we_payload"].get("tokens"), list)
