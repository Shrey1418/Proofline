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