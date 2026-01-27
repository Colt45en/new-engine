import time
from fastapi.testclient import TestClient
from httpx import Response
from httpx import Response
from httpx import Response
from httpx import Response
from httpx import Response
from httpx import Response
from app.main import app

client = TestClient(app)


def test_world_create_list_get_include_chunks() -> None:
    # Create
    resp: Response = client.post(
        "/api/worlds/",
        json={"name": "pytest-smoke", "description": "test", "center_chunk": "C_0_0"},
        timeout=30,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()

    # chunks must be present and be a positive int
    assert "chunks" in body, "create response missing 'chunks'"
    assert isinstance(body["chunks"], int) and body["chunks"] > 0

    world_id = body["id"]

    # Get
    resp_get: Response = client.get(f"/api/worlds/{world_id}")
    assert resp_get.status_code == 200, resp_get.text
    got = resp_get.json()
    assert "chunks" in got and isinstance(got["chunks"], int)

    # List
    resp_list: Response = client.get("/api/worlds/")
    assert resp_list.status_code == 200, resp_list.text
    listed = resp_list.json()
    # confirm the created world is present and has chunks
    found: list[Any] = [w for w in listed if w.get("id") == world_id]
    assert len(found) == 1, "created world not found in list"
    assert "chunks" in found[0] and isinstance(found[0]["chunks"], int)


def test_world_chunks_consistent_across_calls() -> None:
    # Ensure chunks value is consistent between create -> get -> list
    resp: Response = client.post(
        "/api/worlds/",
        json={"name": "pytest-consistency", "description": "test2", "center_chunk": "C_0_0"},
        timeout=30,
    )
    assert resp.status_code == 200
    created = resp.json()
    wid = created["id"]
    chunks_created = created["chunks"]

    resp_get: Response = client.get(f"/api/worlds/{wid}")
    assert resp_get.status_code == 200
    assert resp_get.json()["chunks"] == chunks_created

    resp_list: Response = client.get("/api/worlds/")
    listed = next(w for w in resp_list.json() if w["id"] == wid)
    assert listed["chunks"] == chunks_created
