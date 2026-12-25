import csv
from pathlib import Path

import numpy as np

from filings_rag.components.indexer import VECTORS, load_chunks, load_model
from filings_rag.components.retriever import bm25_rank, fuse, vector_rank

GOLDEN = Path("evals/golden.csv")


def clean(text):
    text = text.lower().replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    return " ".join(text.split())


def matches(text, evidence):
    body = clean(text)
    return any(clean(phrase) in body for phrase in evidence.split("|") if phrase.strip())


def first_hit(ranking, evidence, k=5):
    for rank, chunk in enumerate(ranking[:k], start=1):
        if matches(chunk["text"], evidence):
            return rank
    return 0


def main():
    with GOLDEN.open(encoding="utf-8-sig", newline="") as file:
        rows = [
            row
            for row in csv.DictReader(file)
            if row["split"] == "dev" and row["type"] == "text" and row.get("evidence")
        ]
    if not rows:
        print("No dev text rows with evidence yet. Fill the 'evidence' column.")
        return

    chunks, vectors, model = load_chunks(), np.load(VECTORS), load_model()
    hits = {"vector": [], "bm25": [], "hybrid": []}
    for row in rows:
        ticker, year = row["ticker"], int(row["fiscal_year"])
        filing = [
            c for c in chunks if c["ticker"] == ticker and c["fiscal_year"] == year
        ]
        if not any(matches(c["text"], row["evidence"]) for c in filing):
            print(f"SKIP {row['id']}: evidence not found in any chunk")
            continue
        query = next(iter(model.query_embed(row["question"])))
        query = query / np.linalg.norm(query)
        by_vector = vector_rank(query, vectors, chunks, ticker, year)
        by_words = bm25_rank(row["question"], filing)
        rankings = [by_vector, by_words, fuse(by_vector, by_words)]
        ranks = [first_hit(ranking, row["evidence"]) for ranking in rankings]
        for name, rank in zip(hits, ranks, strict=True):
            hits[name].append(rank)
        print(f"{row['id']} ranks (vector, bm25, hybrid): {ranks}")

    for name, ranks in hits.items():
        if ranks:
            recall = sum(rank > 0 for rank in ranks) / len(ranks)
            mrr = sum(1 / rank for rank in ranks if rank) / len(ranks)
            print(f"{name:7} recall@5={recall:.2f} mrr@5={mrr:.2f} n={len(ranks)}")


if __name__ == "__main__":
    main()