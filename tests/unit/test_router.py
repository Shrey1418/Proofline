import pytest

from filings_rag.components.router import route


@pytest.mark.parametrize(
    ("question", "ticker", "year", "expected"),
    [
        ("What was Tesla's total revenue?", "TSLA", 2025, ("numeric", "revenue")),
        ("What was Rivian's net loss?", "RIVN", 2025, ("numeric", "net_loss")),
        ("What will Tesla's revenue be in 2027?", "TSLA", 2025, ("not_found", None)),
        ("What was Rivian's net loss in Q3 2026?", "RIVN", 2025, ("not_found", None)),
        ("What was BMW's total revenue?", "", 2025, ("not_found", None)),
        ("What was BMW's total revenue?", "TSLA", 2025, ("not_found", None)),
        ("Which customers make up a large share of sales?", "BWA", 2024, ("text", None)),
        ("Why did Ford's revenue change?", "F", 2025, ("text", None)),
    ],
)
def test_route(question, ticker, year, expected):
    assert route(question, ticker, year) == expected
