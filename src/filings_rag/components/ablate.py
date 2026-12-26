import csv
import json
from pathlib import Path

import numpy as np

from filings_rag.components.chunker import SECTIONS, SKIP_ITEMS, chunk_text
from filings_rag.components.evaluate import GOLDEN, first_hit
from filings_rag.components.indexer import CACHE, load_model
from filings_rag.components.retriever import bm25_rank, fuse, vector_rank

OUT = Path("evals/results/retrieval_ablations.csv")
RERANKER = "Xenova/ms-marco-MiniLM-L-6-v2"
SIZES = {600: 100, 1200: 200, 1800: 300}


def build_filing(ticker, year, size, overlap, model):
    path = SECTIONS / f"{ticker}_{year}.json"
    sections = json.loads(path.read_text(encoding="utf-8"))
    chunks = []
    for item, text in sections.items():
        if item in SKIP_ITEMS:
            continue
        for number, piece in enumerate(chunk_text(text, size, overlap)):
            chunks.append(
                {
                    "id": f"{item}-{number}",
                    "ticker": ticker,
                    "fiscal_year": year,
                    "item": item,
                    "text": piece,
                }
            )
    texts = [f"{ticker} {year} Item {c['item']}\n{c['text']}" for c in chunks]
    vectors = np.array(list(model.passage_embed(texts, batch_size=32)))
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    return chunks, vectors


def rerank(question, passages, reranker):
    scores = list(reranker.rerank(question, [p["text"] for p in passages]))
    order = np.argsort(scores)[::-1]
    return [passages[i] for i in order]


def summarise(name, rankings, evidence):
    pairs = list(zip(rankings, evidence, strict=True))
    at5 = [first_hit(r, e, k=5) for r, e in pairs]
    at10 = [first_hit(r, e, k=10) for r, e in pairs]
    return {
        "config": name,
        "recall@5": round(sum(x > 0 for x in at5) / len(at5), 2),
        "recall@10": round(sum(x > 0 for x in at10) / len(at10), 2),
        "mrr@5": round(sum(1 / x for x in at5 if x) / len(at5), 2),
        "n": len(at5),
    }


def main():
    from fastembed.rerank.cross_encoder import TextCrossEncoder

    with GOLDEN.open(encoding="utf-8-sig", newline="") as file:
        rows = [
            row
            for row in csv.DictReader(file)
            if row["split"] == "dev" and row["type"] == "text" and row["evidence"]
        ]
    model = load_model()
    reranker = TextCrossEncoder(model_name=RERANKER, cache_dir=CACHE)
    evidence = [row["evidence"] for row in rows]
    results = []

    for size, overlap in SIZES.items():
        print(f"Embedding with chunk size {size} ...")
        filings, rankings = {}, {}
        for row in rows:
            key = (row["ticker"], int(row["fiscal_year"]))
            if key not in filings:
                filings[key] = build_filing(*key, size, overlap, model)
            chunks, vectors = filings[key]
            question = row["question"]
            query = next(iter(model.query_embed(question)))
            query = query / np.linalg.norm(query)
            by_vector = vector_rank(query, vectors, chunks, *key)
            by_words = bm25_rank(question, chunks)
            hybrid = fuse(by_vector, by_words)
            found = {"hybrid": hybrid}
            if size == 1200:
                found["vector"] = by_vector
                found["bm25"] = by_words
                found["hybrid+rerank"] = rerank(question, hybrid[:20], reranker)
            for name, ranking in found.items():
                rankings.setdefault(name, []).append(ranking)
        for name, ranked in rankings.items():
            results.append(summarise(f"{name}-{size}", ranked, evidence))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    for result in results:
        print(result)


if __name__ == "__main__":
    main()