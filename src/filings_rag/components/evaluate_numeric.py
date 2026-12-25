import csv
import math
from pathlib import Path

from filings_rag.components.router import answer_numeric, route

GOLDEN = Path("evals/golden.csv")


def main():
    with GOLDEN.open(encoding="utf-8-sig", newline="") as file:
        rows = [
            row
            for row in csv.DictReader(file)
            if row["split"] == "dev" and row["type"] == "numeric" and row["answer"]
        ]
    if not rows:
        print("No dev numeric rows with an answer yet. Fill the 'answer' column.")
        return

    correct = 0
    for row in rows:
        ticker, year = row["ticker"], int(row["fiscal_year"])
        kind, metric = route(row["question"], ticker, year)
        result = answer_numeric(metric, ticker, year) if kind == "numeric" else None
        got = result["value"] if result else None
        ok = got is not None and math.isclose(got, float(row["answer"]), rel_tol=0, abs_tol=500_000)
        correct += ok
        tag = result["tag"] if result else "-"
        status = "OK" if ok else "WRONG"
        print(f"{row['id']} {status} expected={row['answer']} got={got} tag={tag}")
    print(f"numeric accuracy={correct / len(rows):.2f} n={len(rows)}")


if __name__ == "__main__":
    main()