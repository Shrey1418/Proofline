import json
import sys
from pathlib import Path

import numpy as np

CHUNKS = Path("data/processed/chunks.jsonl")
VECTORS = Path("data/index/vectors.npy")
CACHE = "data/models"
MODEL = "BAAI/bge-small-en-v1.5"


def load_model():
    from fastembed import TextEmbedding

    return TextEmbedding(model_name=MODEL, cache_dir=CACHE)


def load_chunks():
    with CHUNKS.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def top_k(vectors, query, chunks, ticker=None, year=None, k=5):
    rows = [
        row
        for row, chunk in enumerate(chunks)
        if ticker in (None, chunk["ticker"]) and year in (None, chunk["fiscal_year"])
    ]
    scores = vectors[rows] @ query
    best = np.argsort(scores)[::-1][:k]
    return [(float(scores[i]), chunks[rows[i]]) for i in best]


def build():
    chunks = load_chunks()
    texts = [
        f"{c['ticker']} {c['fiscal_year']} Item {c['item']}\n{c['text']}"
        for c in chunks
    ]
    model = load_model()
    vectors = []
    for vector in model.passage_embed(texts, batch_size=32):
        vectors.append(vector)
        if len(vectors) % 500 == 0:
            print(f"{len(vectors)} of {len(texts)}")
    matrix = np.array(vectors, dtype="float32")
    matrix /= np.linalg.norm(matrix, axis=1, keepdims=True)
    VECTORS.parent.mkdir(parents=True, exist_ok=True)
    np.save(VECTORS, matrix)
    print(f"Saved {matrix.shape} to {VECTORS}")


def search(question, ticker, year):
    query = next(iter(load_model().query_embed(question)))
    query = query / np.linalg.norm(query)
    results = top_k(np.load(VECTORS), query, load_chunks(), ticker, year)
    for score, chunk in results:
        print(f"\n{score:.3f} {chunk['id']}\n{chunk['text'][:300]}")


if __name__ == "__main__":
    if len(sys.argv) == 4:
        search(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    else:
        build()