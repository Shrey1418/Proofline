import math
import re
from collections import Counter

from filings_rag.components.indexer import top_k

POOL = 50


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25_rank(question, chunks, k1=1.5, b=0.75):
    docs = [Counter(tokenize(chunk["text"])) for chunk in chunks]
    lengths = [sum(doc.values()) for doc in docs]
    average = sum(lengths) / len(docs)
    scores = [0.0] * len(docs)
    for word in set(tokenize(question)):
        found = sum(word in doc for doc in docs)
        idf = math.log(1 + (len(docs) - found + 0.5) / (found + 0.5))
        for i, doc in enumerate(docs):
            norm = k1 * (1 - b + b * lengths[i] / average)
            scores[i] += idf * doc[word] * (k1 + 1) / (doc[word] + norm)
    order = sorted(range(len(docs)), key=scores.__getitem__, reverse=True)
    return [chunks[i] for i in order[:POOL]]


def vector_rank(query, vectors, chunks, ticker, year):
    results = top_k(vectors, query, chunks, ticker, year, k=POOL)
    return [chunk for _, chunk in results]


def fuse(*rankings, c=60):
    scores, found = Counter(), {}
    for ranking in rankings:
        for rank, chunk in enumerate(ranking, start=1):
            scores[chunk["id"]] += 1 / (c + rank)
            found[chunk["id"]] = chunk
    return [found[key] for key, _ in scores.most_common()]