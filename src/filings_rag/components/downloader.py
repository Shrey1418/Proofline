"""Download 10-K documents, XBRL company facts and a metadata manifest."""
import json
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

from ..exception import DownloadError
from ..logger import get_logger
from ..utils import SecClient

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/{name}"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
DOC_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{document}"

log = get_logger(__name__)


def lookup_cik(tickers: dict, ticker: str) -> str:
    for row in tickers.values():
        if row["ticker"].upper() == ticker.upper():
            return str(row["cik_str"]).zfill(10)
    raise DownloadError(f"Ticker {ticker} not found in the SEC ticker file")


def ten_k_rows(table: dict) -> list[dict]:
    """Turn EDGAR's column arrays into rows, keeping original 10-Ks only (no amendments)."""
    keys = ["form", "accessionNumber", "filingDate", "reportDate", "primaryDocument"]
    rows = [dict(zip(keys, values)) for values in zip(*(table[k] for k in keys))]
    return [r for r in rows if r["form"] == "10-K"]


def latest_ten_ks(client: SecClient, cik: str, raw: Path, years: int) -> list[dict]:
    name = f"CIK{cik}.json"
    data = client.fetch_json(SUBMISSIONS_URL.format(name=name), raw / "submissions" / name)
    rows = ten_k_rows(data["filings"]["recent"])
    # Busy filers push older 10-Ks out of "recent" into extra files.
    older = sorted(data["filings"].get("files", []), key=lambda f: f["filingTo"], reverse=True)
    for extra in older:
        if len(rows) >= years:
            break
        table = client.fetch_json(
            SUBMISSIONS_URL.format(name=extra["name"]), raw / "submissions" / extra["name"]
        )
        rows += ten_k_rows(table)
    return sorted(rows, key=lambda r: r["reportDate"], reverse=True)[:years]


def download_company(client, ticker: str, cik: str, raw: Path, years: int) -> list[dict]:
    filings = latest_ten_ks(client, cik, raw, years)
    if len(filings) < years:
        log.warning("%s: found %d of %d 10-Ks (new listing or new CIK?)",
                    ticker, len(filings), years)
    client.fetch(FACTS_URL.format(cik=cik), raw / "facts" / f"{ticker}.json")

    records = []
    for row in filings:
        accession = row["accessionNumber"].replace("-", "")
        url = DOC_URL.format(cik=int(cik), accession=accession, document=row["primaryDocument"])
        # Year of period end: fine for December year-ends, check any other company.
        year = int(row["reportDate"][:4])
        path = raw / "filings" / ticker / f"{year}_{accession}.htm"
        client.fetch(url, path)
        log.info("%s FY%d ready", ticker, year)
        records.append({
            "ticker": ticker, "cik": cik, "fiscal_year": year,
            "accession": row["accessionNumber"], "filing_date": row["filingDate"],
            "report_date": row["reportDate"], "url": url, "path": path.as_posix(),
        })
    return records


def main(config_path: str = "config/config.yaml") -> None:
    load_dotenv()
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    client = SecClient(os.getenv("SEC_USER_AGENT", ""), config["requests_per_second"])
    raw = Path(config["raw_dir"])
    tickers = client.fetch_json(TICKERS_URL, raw / "company_tickers.json")

    manifest, failed = [], []
    for ticker in config["companies"]:
        try:
            cik = lookup_cik(tickers, ticker)
            manifest += download_company(client, ticker, cik, raw, config["fiscal_years_to_keep"])
        except DownloadError as err:
            log.error("%s: %s", ticker, err)
            failed.append(ticker)

    (raw / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    log.info("%d filings in manifest; failed: %s", len(manifest), failed or "none")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
