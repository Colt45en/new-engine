from pathlib import Path


def test_chain_engine_doc_exists_and_has_contract() -> None:
    p = Path('docs/prompt-lexicon/chain-engine-v1.md')
    assert p.exists(), 'chain-engine-v1.md is missing from docs/prompt-lexicon/'
    txt: str = p.read_text(encoding='utf-8')
    assert 'Chain Engine V1' in txt, 'Document must contain the header "Chain Engine V1"'
    assert 'JSON I/O contract' in txt or 'JSON I/O contract (canonical)' in txt, 'Document must include the JSON I/O contract section' 
