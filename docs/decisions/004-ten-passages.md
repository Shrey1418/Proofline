# ADR 4: Give the model 10 passages
Status: accepted

Decision: pass the top 10 passages to the generator instead of 5.

Why (dev): complete text answers rose from 11/17 to 14/17. All 8 unsupported
questions were still refused.

Consequences: median text latency rose from 3.10 s to 4.19 s and each call uses
more tokens.
