import csv
import os
from pathlib import Path

from filings_rag.components.evaluate import matches
from filings_rag.components.indexer import load_chunks

PATH = "evals/golden.csv"


def save(rows):
    with open(PATH, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def show(row, chunks):
    filing = [
        c for c in chunks
        if c["ticker"] == row["ticker"] and str(c["fiscal_year"]) == row["fiscal_year"]
    ]
    if row["type"] == "text":
        for chunk in [c for c in filing if matches(c["text"], row["evidence"])][:2]:
            print(f"\n--- {chunk['id']} ---\n{chunk['text']}")
    if row["type"] == "numeric":
        number = f"{abs(int(row['answer'])) // 1_000_000:,}"
        lines = [
            f"{c['id']}: {line}"
            for c in filing
            for line in c["text"].split("\n")
            if number in line
        ]
        print("\n".join(lines[:5]) or f"{number} not found in any passage")


def main():
    with open(PATH, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    chunks = load_chunks()
    for row in rows:
        if row["verified"] == "yes" or not row["answer"]:
            continue
        print("\n" + "=" * 70)
        print(f"{row['id']} [{row['type']}] {row['ticker']} {row['fiscal_year']}")
        print(f"Q: {row['question']}\nA: {row['answer']}")
        show(row, chunks)
        choice = input("\n[y] correct  [n] skip  [o] open filing  [q] quit: ").lower()
        while choice == "o":
            folder = Path("data/raw/filings") / row["ticker"]
            for path in folder.glob(f"{row['fiscal_year']}_*.htm"):
                os.startfile(path.resolve())
            choice = input("[y] correct  [n] skip  [q] quit: ").lower()
        if choice == "q":
            break
        if choice == "y":
            row["verified"] = "yes"
            save(rows)
    done = sum(row["verified"] == "yes" for row in rows)
    print(f"Verified {done} of {len(rows)}")


if __name__ == "__main__":
    main()