from pathlib import Path


def test_nexus_standalone_html_present_and_contains_interactives() -> None:
    p = Path('tools/nexus-standalone.html')
    assert p.exists(), 'tools/nexus-standalone.html is missing'
    txt: str = p.read_text(encoding='utf-8')
    # check for a few key interactive IDs the UI relies on
    for eid: str in ('openOptimizeBtn','job_add','note_list','opt_backdrop'):
        assert eid in txt, f'missing interactive element id: {eid}'
