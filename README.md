# Proofline

Question answering over automotive 10-K filings, where every answer comes with proof.

**Live demo:** https://proofline-4pjby6arafz83me9sxjltk.streamlit.app/

## Why
A 10-K is long, and a language model reading it can invent numbers or facts.
Proofline handles each kind of question differently:

| Question type | How it is answered |
|---|---|
| Number (revenue, assets, R&D) | Looked up in SEC XBRL data; no model involved |
| Text (risks, strategy, events) | Written by a model from retrieved passages, with citations |
| Unsupported | "not found" |

## Coverage
- Companies: Tesla, Ford, GM, Rivian, Aptiv, BorgWarner
- Fiscal years: 2023 to 2025 (18 filings, 10,453 chunks)

## Architecture
```mermaid
flowchart LR
    Q[Question] --> R{Rule router}
    R -->|number| X[SEC XBRL facts]
    R -->|unsupported| N[not found]
    R -->|text| V[Vector search]
    R -->|text| B[BM25 search]
    V --> F[Rank fusion, top 10]
    B --> F
    F --> G[Gemini with citations]
    G --> A[Answer]
    X --> A
```

## Tech stack
| Layer | Tool |
|---|---|
| Language | Python |
| Data source | SEC EDGAR filings and XBRL company facts |
| Embeddings | BAAI/bge-small-en-v1.5 via fastembed (runs on CPU) |
| Vector search | NumPy cosine similarity |
| Keyword search | BM25, written from scratch |
| Fusion | Reciprocal rank fusion |
| Generation | Google Gemini (gemini-3.5-flash-lite), REST API |
| App | Streamlit, hosted on Streamlit Community Cloud |
| Quality | pytest, Ruff, GitHub Actions |

No RAG framework or vector database: at this size NumPy is enough, and every step
stays easy to inspect.

## Evaluation
A hand-verified golden set of 60 questions, split into 40 dev and 20 test.
All choices were made on dev.

### Final test results (20 questions)
| Metric | Test score |
|---|---|
| Text answers complete | 9/9 |
| Numeric accuracy | 7/7 |
| Unsupported refused | 4/4 |
| Median text latency | 2.52 s |

The test set was run once, after all choices were fixed. It is small: with 9 text
questions, a perfect score does not mean the system never misses facts.

### Retrieval (dev, 17 text questions)
| Method | recall@5 | recall@10 | MRR@5 |
|---|---|---|---|
| **Hybrid, 1200 chars (used)** | 0.82 | 1.00 | 0.67 |
| Vector only | 0.76 | 0.94 | 0.54 |
| BM25 only | 0.76 | 0.88 | 0.49 |
| Hybrid + reranker | 0.71 | 0.94 | 0.63 |
| Hybrid, 600 chars | 0.59 | 0.82 | 0.47 |
| Hybrid, 1800 chars | 0.88 | 1.00 | 0.74 |

1800-character chunks gained only one question, below the two-question threshold
for changing the setup.

### Answers (dev)
| Metric | 5 passages | 10 passages (used) |
|---|---|---|
| Text answers complete | 11/17 | 14/17 |
| Numeric accuracy | 15/15 | 15/15 |
| Citation support | 16/17 | 17/17 |
| Unsupported refused | 8/8 | 8/8 |
| Median text latency | 3.10 s | 4.19 s |

## What still fails
- Two answers missed facts that search did not retrieve.
- One answer left out a fact the model had been given.

See the [failure analysis](docs/failure-analysis.md) and [metrics](docs/metrics.md).

## Run locally (Windows PowerShell)
```powershell
git clone https://github.com/Shrey1418/Proofline.git
cd Proofline
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]" streamlit
Copy-Item .env.example .env   # add your GEMINI_API_KEY
streamlit run app/streamlit_app.py
```

The processed data is in the repo. To rebuild it, set `SEC_USER_AGENT` in `.env` and run:

```powershell
python -m filings_rag.components.downloader
python -m filings_rag.components.sectioner
python -m filings_rag.components.chunker
python -m filings_rag.components.indexer
```

## Tests
```powershell
ruff check src tests
pytest -q
```

## Project structure
```
app/                       Streamlit app
src/filings_rag/components download, split, chunk, index, retrieve, route, generate, evaluate
tests/unit/                unit tests
evals/                     golden set and results
docs/                      metrics, failure analysis, decisions
data/                      chunks, vectors and XBRL facts
```

## Limitations
- The dev set is small and was used to make choices, so scores are optimistic.
- Gold answers and review were AI-assisted.
- Answers can miss facts spread across a filing.
- The router uses fixed rules, so number questions must name the company.
- Six companies, three fiscal years. Not investment advice.