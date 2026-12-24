import json
import textwrap
from pathlib import Path

SECTIONS = Path("data/processed/sections")
OUT = Path("data/processed/chunks.jsonl")
SIZE = 1200
OVERLAP = 200
SKIP_ITEMS = {"15", "16"}


def chunk_text(text, size=SIZE, overlap=OVERLAP):
    pieces = []
    for line in text.split("\n"):
        if line.lower() != "table of contents":
            pieces += textwrap.wrap(line, size - overlap - 1)

    chunks, current = [], ""
    for piece in pieces:
        if current and len(current) + 1 + len(piece) > size:
            chunks.append(current)
            tail = current[max(len(current) - overlap, 0) :]
            current = tail.partition(" ")[2]
        current = f"{current}\n{piece}".strip()
    if current:
        chunks.append(current)
    return chunks


def main():
    total = 0
    files = sorted(SECTIONS.glob("*.json"))
    with OUT.open("w", encoding="utf-8") as out:
        for path in files:
            ticker, year = path.stem.split("_")
            sections = json.loads(path.read_text(encoding="utf-8"))
            for item, text in sections.items():
                if item in SKIP_ITEMS:
                    continue
                for number, chunk in enumerate(chunk_text(text)):
                    record = {
                        "id": f"{ticker}-{year}-{item}-{number:04}",
                        "ticker": ticker,
                        "fiscal_year": int(year),
                        "item": item,
                        "text": chunk,
                    }
                    out.write(json.dumps(record) + "\n")
                    total += 1
    print(f"Wrote {total} chunks from {len(files)} filings to {OUT}")


if __name__ == "__main__":
    main()