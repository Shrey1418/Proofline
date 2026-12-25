import re

from filings_rag.components.xbrl import load_facts, lookup

NAMES = {
    "TSLA": "tesla",
    "F": "ford",
    "GM": "gm",
    "RIVN": "rivian",
    "APTV": "aptiv",
    "BWA": "borgwarner",
}
PATTERNS = {
    "rnd": r"research and development",
    "net_loss": r"net loss\b",
    "net_income": r"net income\b",
    "operating_income": r"operating (income|loss)\b",
    "capex": r"capital expenditures?",
    "assets": r"total assets",
    "cash": r"cash and cash equivalents",
    "revenue": r"revenue|net sales",
}

EXPLAIN = r"\brisks?\b|\bwhy\b|\bdescribe|\bexplain|\bhow (does|do|did)\b"

def find_metric(question):
    text = question.lower()
    for metric, pattern in PATTERNS.items():
        if re.search(pattern, text):
            return metric
    return None


def route(question, ticker, year):
    if ticker not in NAMES:
        return "not_found", None
    metric = find_metric(question)
    if metric is None or re.search(EXPLAIN, question.lower()):
        return "text", None
    text = question.lower()
    other_year = any(int(found) != year for found in re.findall(r"\b20\d\d\b", text))
    too_fine = re.search(r"\bq[1-4]\b|quarter|\bwill\b|forecast", text)
    if other_year or too_fine or not re.search(rf"\b{NAMES[ticker]}\b", text):
        return "not_found", None
    return "numeric", metric


def answer_numeric(metric, ticker, year):
    return lookup(load_facts(ticker), metric, year)