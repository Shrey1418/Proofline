from filings_rag.components.evaluate_generator import auto_score, share


def test_auto_score():
    numeric = {"type": "numeric", "answer": "94827000000"}
    assert auto_score(numeric, "94,827,000,000 USD") is True
    assert auto_score(numeric, "not found") is False
    assert auto_score({"type": "unsupported"}, "not found") is True
    assert auto_score({"type": "text"}, "Some answer") is None


def test_share():
    assert share([True, False]) == "0.50 (1/2)"
    assert share([True, None]) == "pending review (1 left)"