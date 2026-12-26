import csv
from pathlib import Path

from filings_rag.components.evaluate import clean
from filings_rag.components.indexer import load_chunks

OUT = Path("found.txt")

# id: words that must all be in the passage
WORDS = {
    "q031": ["total assets", "total liabilities"],
    "q032": ["cash and cash equivalents", "total current assets"],
    "q033": ["total revenues", "total costs and expenses"],
    "q034": ["cash and cash equivalents", "total current assets"],
    "q035": ["total assets", "total current assets"],
    "q036": ["net income attributable to stockholders", "income tax expense"],
    "q037": ["revenues", "cost of revenues", "gross profit", "operating expenses"],
    "q038": ["research and development", "total operating expenses"],
    "q039": ["net sales", "cost of sales", "operating income"],
    "q040": ["net sales", "cost of sales", "operating income"],
    "q041": ["elon musk"],
    "q042": ["energy generation and storage segment"],
    "q043": ["ford blue", "segment"],
    "q044": ["cybersecurity"],
    "q045": ["uaw", "agreement"],
    "q046": ["cybersecurity"],
    "q047": [" r2 "],
    "q048": ["amazon"],
    "q049": ["advanced safety and user experience", "segment"],
    "q050": ["motional"],
    "q051": ["china", "risk"],
    "q052": ["reportable segments"],
    "q053": ["electric vehicle", "adoption"],
    "q054": ["charging forward"],
}


def best(chunks, words, numeric):
    hits = [c for c in chunks if all(w in f" {clean(c['text'])} " for w in words)]
    if numeric:
        hits.sort(key=lambda c: c["item"] != "8")
        return hits[:3]
    hits.sort(key=lambda c: -sum(clean(c["text"]).count(w.strip()) for w in words))
    return hits[:4]


def main():
    with open("evals/golden.csv", encoding="utf-8-sig", newline="") as file:
        rows = {row["id"]: row for row in csv.DictReader(file)}
    chunks = load_chunks()
    with OUT.open("w", encoding="utf-8") as out:
        for key, words in WORDS.items():
            row = rows[key]
            year = int(row["fiscal_year"])
            filing = [
                c for c in chunks if c["ticker"] == row["ticker"] and c["fiscal_year"] == year
            ]
            hits = best(filing, words, row["type"] == "numeric")
            out.write(f"\n##### {key} {row['ticker']} {year} {row['question']}\n")
            for chunk in hits:
                out.write(f"\n{chunk['id']} (Item {chunk['item']})\n{chunk['text']}\n")
            print(f"{key}: {len(hits)} passages")


if __name__ == "__main__":
    main()