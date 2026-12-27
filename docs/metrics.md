# Metrics
- Retrieval recall@5: the correct section is in the top 5 passages (text questions)
- MRR: how high the first correct passage ranks
- Numeric accuracy: value matches XBRL, same unit and fiscal year
- Answer correctness: manual check, correct or wrong (text questions)
- Citation accuracy: the cited passage supports the answer
- Abstention recall: unsupported questions answered "not found"
- False abstention rate: answerable questions answered "not found"
- Latency: median seconds per question

Rule: tune on dev only. Run test only for final results.


## Retrieval results (dev text, n=17)

A hit means a passage containing an evidence phrase is in the top 5.

| Method | recall@5 | MRR@5 |
|---|---|---|
| Vector | 0.76 | 0.54 |
| BM25 | 0.76 | 0.49 |
| Hybrid | 0.82 | 0.67 |

Numeric accuracy (dev, n=15): 1.00


## Generator results (dev, gemini-3.5-flash-lite)

Text answers are correct only if they contain the key facts of the gold answer and nothing wrong.

| Metric | Score |
|---|---|
| Answer correctness (text) | 0.65 (11/17) |
| Numeric accuracy | 1.00 (15/15) |
| Citation support | 0.94 (16/17) |
| Abstention recall | 1.00 (8/8) |
| False abstention rate | 0.00 (0/32) |
| Median latency | text 3.10 s, numeric 0.08 s |

Limits: small dev set; gold answers and review were AI-assisted.


## Retrieval ablations (dev text, n=17)

| Config | recall@5 | recall@10 | MRR@5 |
|---|---|---|---|
| hybrid-600 | 0.59 | 0.82 | 0.47 |
| hybrid-1200 | 0.82 | 1.00 | 0.67 |
| vector-1200 | 0.76 | 0.94 | 0.54 |
| bm25-1200 | 0.76 | 0.88 | 0.49 |
| hybrid+rerank-1200 | 0.71 | 0.94 | 0.63 |
| hybrid-1800 | 0.88 | 1.00 | 0.74 |

Kept hybrid-1200: hybrid-1800 gains only one question, below the two-question threshold.


## Generator: 5 vs 10 passages (dev)

| Metric | 5 passages | 10 passages |
|---|---|---|
| Answer correctness (text) | 11/17 | 14/17 |
| Numeric accuracy | 15/15 | 15/15 |
| Citation support | 16/17 | 17/17 |
| Abstention recall | 8/8 | 8/8 |
| False abstention rate | 0/32 | 0/32 |
| Median latency (text) | 3.10 s | 4.19 s |

Chose 10 passages. Chosen on dev, so test results may be lower.

## Final test results

| Metric | Test score |
|---|---|
| Text answers complete | 9/9 |
| Numeric accuracy | 7/7 |
| Unsupported refused | 4/4 |
| Median text latency | 2.52 s |

The test set was run once, after all choices were fixed. It is small: with 9 text
questions, a perfect score does not mean the system never misses facts.
