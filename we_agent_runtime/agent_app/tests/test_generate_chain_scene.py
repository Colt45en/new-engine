from typing import Any, Dict
from we_agent_runtime.agent_app.scripts.generate_chain_scene import generate_scene


def test_generate_scene_shape_and_flags() -> None:
    scene: Dict[str, Any] = generate_scene()
    assert isinstance(scene, dict)
    assert "sensory_engine" in scene and "draft_paragraph" in scene
    se = scene["sensory_engine"]
    assert se.get("time") and se.get("sound")
    # ensure speculative flags exist at least in one element
    sight = se.get("sight_color_depth", [])
    assert any(x.get("speculative") is True or x.get("speculative") is False for x in sight)
    assert isinstance(scene["draft_paragraph"], str) and len(scene["draft_paragraph"]) > 50
