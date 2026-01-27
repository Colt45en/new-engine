#!/usr/bin/env python3
"""
Generate a lexicon entry markdown skeleton for a given word.
Python 3.11+
"""

import argparse
from datetime import date

TEMPLATE = """# AI Prompt Lexicon Entry: {word_title}

## Root Meaning
{root_meaning}

## Core Function in Prompting
{core_function}

## Example Prompt Use
- "{ex1}"
- "{ex2}"
- "{ex3}"

---

## Synonyms (Action-Oriented, Prompt-Friendly)
1. **{syn1}** — {syn1_meaning}
2. **{syn2}** — {syn2_meaning}
3. **{syn3}** — {syn3_meaning}
4. **{syn4}** — {syn4_meaning}
5. **{syn5}** — {syn5_meaning}

---

## Best Practices
- Be specific about the target metric or outcome.
- Add constraints (budget, time, style, safety, resources).
- Ask for measurable outputs (benchmarks, before/after deltas).

Generated: {today}
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("word", help="Word to generate a lexicon entry for")
    ap.add_argument("--root-meaning", default="(fill in root meaning / etymology)")
    ap.add_argument("--core-function", default="(fill in how the word steers prompting behavior)")
    args: argparse.Namespace = ap.parse_args()

    word_title = args.word.strip().title()
    out: str = TEMPLATE.format(
        word_title=word_title,
        root_meaning=args.root_meaning,
        core_function=args.core_function,
        ex1=f"{word_title} this code for speed without changing behavior.",
        ex2=f"{word_title} this workflow to reduce errors and cycle time.",
        ex3=f"{word_title} this prompt to produce more deterministic outputs.",
        syn1="Refine",
        syn1_meaning="polish for accuracy",
        syn2="Streamline",
        syn2_meaning="simplify for efficiency",
        syn3="Enhance",
        syn3_meaning="improve quality or value",
        syn4="Maximize",
        syn4_meaning="push toward full potential",
        syn5="Distill",
        syn5_meaning="extract essentials",
        today=str(date.today()),
    )

    print(out)


if __name__ == "__main__":
    main()
