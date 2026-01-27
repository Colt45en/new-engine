"""Generate a .docx from the prompt-lexicon Markdown file.

Usage:
    python generate_docx.py optimize-lexicon.md optimize-lexicon.docx

This script is intentionally lightweight and optional — CI job will run it if requested.
Requires: python-docx (only for generation; tests do not depend on it).
"""
from __future__ import annotations
import sys
from pathlib import Path

SRC_TEMPLATE = "optimize-lexicon.md"


def md_to_docx(src: Path, dest: Path) -> None:
    try:
        from docx import Document
    except Exception as exc: Exception:
        raise SystemExit("python-docx is required to generate .docx (pip install python-docx)") from exc

    txt: str = src.read_text(encoding="utf-8")
    doc = Document()
    # Simple conversion: treat Markdown headings and paragraphs naively.
    for line: str in txt.splitlines():
        line: str = line.rstrip()
        if not line:
            doc.add_paragraph("")
            continue
        if line.startswith('# '):
            doc.add_heading(line[2:].strip(), level=1)
            continue
        if line.startswith('## '):
            doc.add_heading(line[3:].strip(), level=2)
            continue
        if line.startswith('### '):
            doc.add_heading(line[4:].strip(), level=3)
            continue
        # simple table handling: skip (Markdown tables are preserved as text)
        doc.add_paragraph(line)
    doc.save(dest)


if __name__ == '__main__':
    src: Path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / SRC_TEMPLATE
    dest: Path = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix('.docx')
    md_to_docx(src, dest)
    print(f"Wrote: {dest}")
