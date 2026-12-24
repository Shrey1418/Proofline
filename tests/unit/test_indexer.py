import numpy as np

from filings_rag.components.indexer import top_k


def test_top_k_filters_by_company_and_ranks_by_score():
    chunks = [
        {"ticker": "TSLA", "fiscal_year": 2025},
        {"ticker": "F", "fiscal_year": 2025},
        {"ticker": "TSLA", "fiscal_year": 2025},
    ]
    vectors = np.array([[0.0, 1.0], [1.0, 0.0], [0.8, 0.6]])
    results = top_k(vectors, np.array([1.0, 0.0]), chunks, "TSLA", 2025)
    assert [chunk for _, chunk in results] == [chunks[2], chunks[0]]