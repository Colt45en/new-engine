"""Generate a Chain Engine V1 sample scene (deterministic, offline) and print JSON + POV paragraph.

Usage:
  python -m we_agent_runtime.agent_app.scripts.generate_chain_scene
  python we_agent_runtime/agent_app/scripts/generate_chain_scene.py --brief '{"goal":"..."}'

This is intentionally offline and deterministic (no external LLM calls).
"""
from __future__ import annotations
import json
import argparse
from typing import Any, Dict, Optional


DEFAULT_BRIEF = {
    "goal": "cross the market unseen to reach Gate B",
    "stakes": "capture = blacksite interrogation",
    "setting": "rainy bazaar, 23:58",
    "constraints": ["2 minutes to curfew", "crowd thinning", "slick ground"],
    "style_notes": ["noir", "mythic minimalism"],
}


def _sample_scene(brief: Dict[str, Any]) -> Dict[str, Any]:
    # Deterministic sample that follows Chain Engine V1 contract
    scene = {
        "sensory_engine": {
            "time": {"pacing": "rapid", "clock": "2 minutes to curfew", "speculative": False},
            "sight_color_depth": [
                {"detail": "sodium lamps puddling on wet tarps; alley gutters reflecting fractured neon", "speculative": True},
            ],
            "sound": [
                {"detail": "drain grates gurgle beneath footfall; a distant metal shutter snaps closed", "speculative": False}
            ],
            "touch_temp": [{"detail": "rain beads cold under the collar; rubber soles bite then slide", "speculative": False}],
            "smell_taste": [{"detail": "ozone and cardamom steam", "speculative": True}],
            "internal": [{"detail": "breath counted; pulse high in the throat", "speculative": False}],
            "emotion_shift": {"from": "wary", "to": "decided", "triggers": ["overheard curfew code at Gate B"]},
            "perception_filters": ["ignores vendor chatter; locks on radio cadence"]
        },
        "living_world": {
            "npc_microevents": [
                {"event": "vendor haggles a forged permit at stall seven", "speculative": True},
                {"event": "two guards at Gate B swap posts with practiced silence", "speculative": False}
            ],
            "overheard": [{"line": "\u2014schedule moved up. tonight.", "foreshadow": True, "speculative": True}],
            "foreshadow_notes": ["shift swap implies a predictable window when the latch resets (foreshadow:true)"]
        },
        "control_layers": {
            "mind": {"levers": ["count breaths 4-in,6-out"]},
            "system": {"levers": ["time crossing to shift swap"]},
            "reality": {"motif": "mirrors = truth inversion", "rules_bent": ["reflections show attention, not position"]}
        },
        "draft_paragraph": (
            "Curfew compresses the bazaar into a wet throat of tarps; consequently the crowd thins to ragged islands. "
            "I count four in, six out and keep my shoulders low while the grates gurgle beneath my feet. Moreover a shutter snaps and, as a result, "
            "the two at Gate B swap posts without looking up. My soles find purchase, then slip on oil; nevertheless the ache in my thighs hardens into a decision. "
            "A voice needles the drizzle: \u2014\u201cschedule moved up... tonight\u201d, and therefore I go. Thus I cut through the last cluster of buyers, part of the market tide, while the city keeps talking behind me."
        ),
        "deconstruction_12": {"available": False, "report": None},
    }

    # merge a few brief-specified touches (non-destructive)
    scene["meta_brief"] = {k: v for k, v in brief.items() if k in ("goal", "stakes", "setting")}
    return scene


def generate_scene(brief: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    brief = brief or DEFAULT_BRIEF
    return _sample_scene(brief)


def main(argv: Optional[list] = None) -> int:
    p = argparse.ArgumentParser(description="Generate a Chain Engine V1 sample scene (deterministic)")
    p.add_argument("--brief", type=str, default=None, help="JSON string with scene_brief to override defaults")
    p.add_argument("--json", action="store_true", help="print machine JSON only")
    args: argparse.Namespace = p.parse_args(argv)

    brief = DEFAULT_BRIEF
    if args.brief:
        try:
            brief_update = json.loads(args.brief)
            brief = {**brief, **brief_update}
        except Exception:
            print("Failed to parse --brief JSON; using defaults")
    scene: Dict[str, Any] = generate_scene(brief)
    if args.json:
        print(json.dumps(scene, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(scene, ensure_ascii=False, indent=2))
        print("\n---\nPOV:\n")
        print(scene["draft_paragraph"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
