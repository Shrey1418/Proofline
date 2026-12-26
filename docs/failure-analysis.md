# Failure analysis (dev set)

## Summary
With 10 passages, 14 of 17 text answers were complete. Numeric answers were 15/15
and all 8 unsupported questions returned "not found".

## Remaining failures

| Question | Missing fact | Cause |
|---|---|---|
| q013 Tesla battery cells | Raw material price and supply risk | Retrieval: not in top 10 |
| q022 Aptiv semiconductors | Price swings, past shortage | Retrieval: not in top 10 |
| q053 BorgWarner EV adoption | Portfolio strategy may not succeed | Generation: passage given, fact omitted |

## Patterns
- Retrieval: facts for one question are spread across several parts of a filing,
  and a single search query does not reach all of them.
- Generation: the model can leave out a fact even when it has the passage.

## Fixed by moving from 5 to 10 passages
q016, q023 and q049. Text correctness rose from 11/17 to 14/17, and median
latency rose from 3.10 s to 4.19 s.

## Ideas not tested
- Split a question into several search queries.
- Ask the model to list every relevant point.
- Larger chunks (1800 gained one question in retrieval).

## Limits
- 17 text questions: one question is about 6 points.
- Gold answers and review were AI-assisted.
- The first manual review passed incomplete answers and had to be corrected.
- The retrieval metric checks one evidence phrase, not all facts in the answer.