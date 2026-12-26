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


## Numeric results (dev, n=8)

Answers come from SEC XBRL data. A match must be within 500,000 USD of the value read from the filing.

| Metric | Score |
|---|---|
| Numeric accuracy | 1.00 |

Limit: the router covers 8 metrics, and test rows have not been run.