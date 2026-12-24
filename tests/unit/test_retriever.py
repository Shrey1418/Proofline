from filings_rag.components.evaluate import first_hit
from filings_rag.components.retriever import bm25_rank, fuse

CHUNKS = [
    {"id": "a", "text": "Legal proceedings could affect cash flows."},
    {"id": "b", "text": "We need more battery cells from suppliers\u2019 plants."},
    {"id": "c", "text": "Warranty reserves may be insufficient."},
]


def test_bm25_puts_matching_chunk_first():
    assert bm25_rank("battery cell suppliers", CHUNKS)[0]["id"] == "b"


def test_fuse_rewards_agreement():
    first, second, third = CHUNKS
    assert fuse([first, second], [second, third])[0]["id"] == "b"


def test_first_hit_ignores_case_and_curly_quotes():
    assert first_hit(CHUNKS, "Suppliers' PLANTS") == 2
    assert first_hit(CHUNKS, "tariffs") == 0