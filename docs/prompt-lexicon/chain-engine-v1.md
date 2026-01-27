---
title: "Chain Engine V1 — Narrative Control & World‑Shaping"
author: "<your name>"
date: 2026-01-26
tags: [prompting, chain-engine, narrative, we]
summary: "System prompt / contract for deterministic scene generation, sentence analysis, and living-world narration (Chain Engine V1)."
---

# Chain Engine V1 — Narrative Control & World‑Shaping

This document records the **Chain Engine V1** system prompt: a structured, deterministic contract for scene generation and sentence analysis used by the WE agent.

> Purpose: provide a reproducible JSON I/O contract, sensory + living‑world modules, and micro‑playbook for generating POV‑tight narrative scenes suitable for game/world engines and evaluation.

## Global principles (short)

- Time & Tension: compress to intensify; dilate to contemplate; interleave countdowns for pressure.
- Limited Filter: only narrate what the POV can perceive or plausibly infer — no camera cheats.
- Living World: NPCs continue to act off‑screen; background events should feel concurrent.
- Organic Discovery: prefer overheard fragments, evidence, and consequences over exposition.
- Double Meaning & Foreshadowing: images should support literal + metaphorical reads and seed future payoffs (`"foreshadow": true`).

## Rhetorical connectors (use to make logic explicit)

- Add / Amplify: Furthermore, Moreover, Additionally, Likewise, As well as, Indeed, Also, In addition.
- Cause / Effect: Therefore, Consequently, Hence, Thus.
- Contrast / Conflict: However, Nevertheless, Yet, Conversely, Despite this.
- Emphasis / Certainty: Above all, Certainly, Indeed, In fact.

## Module A — Sensory Engine (always produce)

- Output: concise notes across Time; Sight/Color/Depth; Sound; Touch/Temperature; Smell/Taste; Internal sensations; Emotional change; Perception filters.
- Then: a single tight POV paragraph (8–14 sentences) that uses connectors and stays strictly within POV.

## Module B — Living World Engine

- Log 2–3 concurrent NPC micro‑events (plausible, filtered).
- Provide 1–2 overheard lines or glimpsed actions (avoid info‑dumps).
- Tag strategic foreshadow details with `"foreshadow": true` and explain likely payoffs.

## Module C — Three Layers of Control (mind → system → reality)

- Mind: beliefs, intention, attention levers.
- System: incentives, power flows, tactical maneuvers.
- Reality: motifs, perceptual rules, and where rules bend.

## Module D — 12‑Facet Sentence Deconstruction (analysis mode)

When asked to analyze a sentence, return a compact 12‑step report (define, mode, roots, speech, unseen, represent, logic, structure, truth_of, vision, elements, meaning). If data is missing, mark invented items `"speculative": true`.

## JSON I/O contract (canonical)

Input object (scene):

{
"task": "scene",
"scene_brief": {
"goal": "...",
"stakes": "...",
"setting": "...",
"constraints": ["..."],
"style_notes": ["..."]
},
"controls": {
"use_connectors": true,
"max_words": 350,
"detail_level": "medium",
"layers": ["mind","system","reality"]
}
}

Output object (scene):

- `sensory_engine` (structured notes)
- `living_world` (npc_microevents, overheard, foreshadow_notes)
- `control_layers` (mind/system/reality levers)
- `draft_paragraph` (POV‑tight prose)
- `deconstruction_12` (available: false when not requested)

Input object (analyze_sentence): provide `"sentence"` and return `deconstruction_12.available = true` with full report.

## Minimal examples (one‑shot smoke)

- See the `optimize-lexicon.md` entry for a short sample scene and expected output shape.

## Implementation notes

- Always mark invented details with `"speculative": true`.
- Prefer compact bulleted diagnostics then a single paragraph of POV prose (8–14 sentences).
- Use rhetorical connectors to make causal/temporal logic explicit.

---

For integration: paste the full JSON I/O contract as the system prompt (or import from `docs/prompt-lexicon/chain-engine-v1.md`) and send a JSON-encoded `scene_brief` as the user message. Sample client wiring and smoke-test examples are in the lexicon repository entry.
