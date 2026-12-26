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