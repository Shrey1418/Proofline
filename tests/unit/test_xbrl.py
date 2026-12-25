from filings_rag.components.xbrl import lookup


def row(val, end, filed, start=None, form="10-K"):
    data = {"val": val, "end": end, "filed": filed, "form": form, "accn": "x"}
    if start:
        data["start"] = start
    return data


def facts(tag, rows):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}}}}}


def test_takes_full_year_from_first_10k():
    rows = [
        row(25, "2024-12-31", "2025-01-30", start="2024-10-01"),
        row(101, "2024-12-31", "2026-01-30", start="2024-01-01"),
        row(100, "2024-12-31", "2025-01-30", start="2024-01-01"),
    ]
    assert lookup(facts("Revenues", rows), "revenue", 2024)["value"] == 100


def test_balance_uses_year_end_and_skips_quarterly_forms():
    rows = [
        row(7, "2024-12-31", "2025-01-01", form="10-Q"),
        row(9, "2024-12-31", "2025-01-30"),
    ]
    assert lookup(facts("Assets", rows), "assets", 2024)["value"] == 9


def test_missing_year_returns_none():
    assert lookup(facts("Assets", []), "assets", 2030) is None