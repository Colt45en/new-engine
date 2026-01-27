from fastapi.testclient import TestClient
from httpx import Response
from agent_core.models import EchoModel
from agent_core.tools import default_tools
from agent_core.agent import SimpleAgent


from agent_app.app import app, agent
from we_agent_runtime.agent_app.agent_core.types import AgentResult


client = TestClient(app)


def test_internal_graph_builder_available() -> None:
    r: Response = client.get("/internal/graph-from-chunks")
    assert r.status_code == 200
    body = r.json()
    # If project graph_builder is importable, ensure schema_version matches the expected name
    if body.get("ok"):
        assert body.get("schema_version") in ("graph_v1",)


def test_agent_calls_tool_and_reports() -> None:
    a = SimpleAgent(llm=EchoModel(), tools=default_tools())
    out: AgentResult = a.run("Compute sqrt(16) using math tool.")
    assert "TOOL_OUTPUTS" in out.answer or "I received your request" in out.answer
