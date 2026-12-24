from filings_rag.components.sectioner import split_items, to_lines


def test_split_items_skips_contents_and_keeps_body():
    body = "word " * 200
    raw = (
        "<table><tr><td>Item 1.</td><td>Business</td></tr>"
        "<tr><td>Item 1A.</td><td>Risk Factors</td></tr></table>"
        f"<p><span>I</span>TEM 1. BUSINESS</p><p>{body}</p>"
        "<p>Item 7 of this report has more detail.</p>"
        f"<p>ITEM&#160;1A. RISK FACTORS</p><p>{body}</p>"
    )
    sections = split_items(to_lines(raw))
    assert set(sections) == {"1", "1A"}
    assert "Item 7 of this report" in sections["1"]
    assert sections["1A"].startswith("ITEM 1A. RISK FACTORS")