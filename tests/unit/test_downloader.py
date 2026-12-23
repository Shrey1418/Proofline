import json

import pytest

from filings_rag.components.downloader import download_company, lookup_cik
from filings_rag.exception import DownloadError
from filings_rag.utils import SecClient


def table(*rows):
    keys = ["form", "accessionNumber", "filingDate", "reportDate", "primaryDocument"]
    return {k: [r[i] for r in rows] for i, k in enumerate(keys)}


def filing(year, form="10-K"):
    return (form, f"0000000001-{year + 1}-000001", f"{year + 1}-02-01", f"{year}-12-31", "a.htm")


class FakeResponse:
    def __init__(self, body, status=200):
        self.content, self.status_code = json.dumps(body).encode(), status


class FakeSession:
    def __init__(self):
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append(url)
        if url.endswith("submissions/CIK0000000001.json"):
            recent = table(filing(2025), filing(2025, "10-K/A"), filing(2024))
            older = [{"name": "old.json", "filingTo": "2024-03-01"}]
            return FakeResponse({"filings": {"recent": recent, "files": older}})
        if url.endswith("old.json"):
            return FakeResponse(table(filing(2023), filing(2022)))
        return FakeResponse({})


def client(session):
    return SecClient("Test Person test@test.org", 10, session)


def test_lookup_cik_pads_to_ten_digits():
    assert lookup_cik({"0": {"cik_str": 37996, "ticker": "F"}}, "f") == "0000037996"
    with pytest.raises(DownloadError):
        lookup_cik({}, "NOPE")


def test_latest_three_skips_amendments_reads_older_files_and_caches(tmp_path):
    session = FakeSession()
    records = download_company(client(session), "X", "0000000001", tmp_path, 3)
    assert [r["fiscal_year"] for r in records] == [2025, 2024, 2023]
    first_run = len(session.calls)
    download_company(client(session), "X", "0000000001", tmp_path, 3)
    assert len(session.calls) == first_run


def test_placeholder_user_agent_is_rejected():
    with pytest.raises(DownloadError):
        SecClient("Your Name your.email@example.com")
