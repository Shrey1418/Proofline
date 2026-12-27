# ADR 6: Small, free stack
Status: accepted

Decision: NumPy for vector search, own BM25, fastembed on CPU, Gemini free tier,
Streamlit Community Cloud. No RAG framework or vector database.

Why: about 10,000 chunks fit in memory, every step stays easy to inspect, and there
is no cost.

Consequences: a much larger corpus would need an index or database. The free model
tier has rate limits.
