import html
import json
import re
from collections import defaultdict
from pathlib import Path

RAW = Path("data/raw")
TICKERS = ["TSLA", "F", "GM", "RIVN", "APTV", "BWA"]
YEARS_PER_COMPANY = 3


def find_filings(node, context=()):
    if isinstance(node, dict):
        texts = [v for v in node.values() if isinstance(v, str)]
        docs = [v for v in texts if v.lower().endswith((".htm", ".html"))]
        local = [d for d in docs if not d.startswith("http")]
        if local:
            yield context, node, local
            return
        for key, value in node.items():
            yield from find_filings(value, context + (key,))
    elif isinstance(node, list):
        for item in node:
            yield from find_filings(item, context)


def locate(name):
    path = Path(name.replace("\\", "/"))
    for candidate in (path, RAW / path):
        if candidate.is_file():
            return candidate
    matches = list(RAW.rglob(path.name))
    return matches[0] if len(matches) == 1 else None


def inspect(path):
    raw = path.read_text(encoding="utf-8", errors="ignore")
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = " ".join(text.split()).lower()
    problems = []
    if len(text) < 100_000:
        problems.append("text too short")
    if "risk factors" not in text:
        problems.append("no 'Risk Factors'")
    if "10-k" not in text:
        problems.append("no '10-K'")
    return len(text), problems


manifest = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
counts = defaultdict(int)
seen = set()
bad = 0

for context, record, docs in find_filings(manifest):
    values = list(context) + [str(v) for v in record.values()] + re.split(r"[\\/_]", docs[0])
    ticker = next((t for t in TICKERS if t in values), "UNKNOWN")
    path = next((p for p in map(locate, docs) if p), None)

    if path is None:
        bad += 1
        print(f"CHECK {ticker}: file not found: {docs}")
        continue
    if path in seen:
        bad += 1
        print(f"CHECK {ticker}: same file listed twice: {path}")
        continue

    seen.add(path)
    counts[ticker] += 1
    length, problems = inspect(path)
    bad += bool(problems)
    status = "CHECK" if problems else "OK   "
    dates = {k: v for k, v in record.items() if re.search("year|date|period", k, re.IGNORECASE)}
    print(f"{status} {ticker} {path.name} chars={length:,} {dates} {', '.join(problems)}")

print()
for ticker in TICKERS:
    flag = "OK   " if counts[ticker] == YEARS_PER_COMPANY else "CHECK"
    bad += flag == "CHECK"
    print(f"{flag} {ticker}: {counts[ticker]} of {YEARS_PER_COMPANY} filings")

print(f"\nTotal filings: {len(seen)} (expected {len(TICKERS) * YEARS_PER_COMPANY}), issues: {bad}")