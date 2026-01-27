from pathlib import Path


def test_raymarching_cinema_exists_and_has_essential_ids() -> None:
    p = Path('tools/raymarching-cinema.html')
    assert p.exists(), 'tools/raymarching-cinema.html is missing'
    txt: str = p.read_text(encoding='utf-8')
    for eid: str in ('canvas-container','record-btn','download-btn','result-video','complexity'):
        assert eid in txt, f'missing interactive id: {eid}'
