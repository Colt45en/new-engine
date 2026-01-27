from pathlib import Path


def test_workspace_pro_demo_exists_and_has_essential_ids() -> None:
    p = Path('tools/workspace-pro-textra.html')
    assert p.exists(), 'tools/workspace-pro-textra.html is missing'
    txt: str = p.read_text(encoding='utf-8')
    for eid: str in ('note-list','note-content-textra','task-input','cmdk-input'):
        assert eid in txt, f'missing interactive id: {eid}'
