# ADR 3: Hybrid retrieval with 1200-character chunks
Status: accepted

Decision: combine vector search and BM25 with reciprocal rank fusion, on chunks of
1200 characters with 200 overlap, within one company and year.

Why (dev, recall@5): hybrid 0.82, vector 0.76, BM25 0.76, reranker 0.71.
1800-character chunks reached 0.88, only one question more, below the
two-question threshold.

Consequences: revisit chunk size if the golden set grows.
