import re
from pathlib import Path

SKILLS_DIR: Path = Path(__file__).resolve().parents[1].parent / 'docs' / 'skills'

FRONTMATTER_RE: re.Pattern[str] = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def _parse_frontmatter(text: str) -> dict:
    m: re.Match[str] | None = FRONTMATTER_RE.search(text)
    if not m:
        return {}
    fm: str | re.Any = m.group(1)
    data = {}
    for line: str | re.Any in fm.splitlines():
        line: str | re.Any = line.strip()
        if not line or line.startswith('#'):
            continue
        if ':' not in line:
            continue
        k, v = line.split(':', 1)
        data[k.strip()] = v.strip()
    return data


def test_all_skills_have_valid_skill_md() -> None:
    assert SKILLS_DIR.exists(), f"skills directory not found: {SKILLS_DIR}"
    skills: list[Path] = [p for p: Path in SKILLS_DIR.iterdir() if p.is_dir()]
    assert skills, "no skill directories found under docs/skills"

    for skill: Path in skills:
        skill_md: Path = skill / 'SKILL.md'
        assert skill_md.exists(), f"{skill.name} missing SKILL.md"
        txt: str = skill_md.read_text(encoding='utf-8')
        fm = _parse_frontmatter(txt)
        assert fm, f"{skill.name}/SKILL.md missing YAML frontmatter"
        # frontmatter must contain exactly name and description (no extras)
        assert 'name' in fm and fm['name'], f"{skill.name}/SKILL.md missing 'name'"
        assert 'description' in fm and fm['description'], f"{skill.name}/SKILL.md missing 'description'"
        # Ensure frontmatter is minimal (no unexpected keys)
        extra = set(fm.keys()) - {'name', 'description'}
        assert not extra, f"{skill.name}/SKILL.md frontmatter has unexpected keys: {extra}"

        # Body length guidance: keep SKILL.md reasonably small
        body_lines: list[str] = txt.splitlines()
        assert len(body_lines) <= 800, f"{skill.name}/SKILL.md is very long ({len(body_lines)} lines)"
