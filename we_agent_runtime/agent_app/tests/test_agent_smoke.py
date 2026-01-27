from agent_core.models import EchoModel
from agent_core.tools import default_tools
from agent_core.agent import SimpleAgent
from we_agent_runtime.agent_app.agent_core.types import AgentResult


def test_agent_runs() -> None:
    a = SimpleAgent(llm=EchoModel(), tools=default_tools())
    res: AgentResult = a.run("hello")
    assert isinstance(res.answer, str)
    assert len(res.answer) > 0
