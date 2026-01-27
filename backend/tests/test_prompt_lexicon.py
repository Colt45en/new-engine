import re
from datetime import datetime
from pathlib import Path

FRONTMATTER_RE: re.Pattern[str] = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def _parse_frontmatter(text: str) -> dict:
    m: re.Match[str] | None = FRONTMATTER_RE.search(text)
    if not m:
        return {}
    body: str | re.Any = m.group(1)
    out = {}
    # very small YAML-lite parser for our constrained frontmatter
    key = None
    for line in body.splitlines():
        line = line.rstrip()
        if not line:
            continue
        if ':' in line and not line.lstrip().startswith('-'):
            k, v = line.split(':', 1)
            key: str | re.Any = k.strip()
            v: str | re.Any = v.strip()
            if v.startswith('[') and v.endswith(']'):
                # inline list
                items: list[str | Any] = [i.strip().strip('\"\'') for i in v[1:-1].split(',') if i.strip()]
                out[key] = items
            else:
                out[key] = v.strip(' "')
        elif line.lstrip().startswith('-') and key:
            out.setdefault(key, [])
            out[key].append(line.lstrip().lstrip('-').strip(' \"'))
    return out


def test_optimize_lexicon_frontmatter_exists_and_valid() -> None:
    p = Path('docs/prompt-lexicon/optimize-lexicon.md')
    assert p.exists(), 'optimize-lexicon.md is missing from docs/prompt-lexicon/'
    txt: str = p.read_text(encoding='utf-8')
    fm = _parse_frontmatter(txt)
    assert fm, 'Missing YAML frontmatter in optimize-lexicon.md'

    required: set[str] = {'title', 'author', 'date', 'tags', 'summary'}
    assert required.issubset(set(fm.keys())), f'Frontmatter missing required keys: {required - set(fm.keys())}'

    # date should parse as ISO date (YYYY-MM-DD)
    try:
        datetime.strptime(fm['date'], '%Y-%m-%d')
    except Exception:
        raise AssertionError('Frontmatter `date` must be YYYY-MM-DD')

    assert isinstance(fm['tags'], list) and fm['tags'], 'Frontmatter `tags` must be a non-empty list'
    assert fm['summary'] and len(fm['summary']) > 10, 'Frontmatter `summary` is too short'
