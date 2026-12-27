# Proofline

Ask questions about the 10-K filings of six automotive companies and get answers with
proof. 
Live demo: https://proofline-4pjby6arafz83me9sxjltk.streamlit.app/

## How it works
- Number questions are answered from SEC XBRL data, not by a language model.
- Text questions search one filing (vector + BM25, rank fusion). The top 10 passages
  go to Gemini, which must cite them.
- Questions the data does not support should return "not found".

## Results (dev set)
| Metric | Score |
|---|---|
| Text answers complete | 14/17 |
| Numeric accuracy | 15/15 |
| Unsupported refused | 8/8 |

Details: [metrics](docs/metrics.md), [failure analysis](docs/failure-analysis.md).

## Run it (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]" streamlit
Copy-Item .env.example .env   # then add your GEMINI_API_KEY
streamlit run app/streamlit_app.py
```

To rebuild the data, set `SEC_USER_AGENT` in `.env`, then run these modules in order
with `python -m filings_rag.components.<name>`: downloader, sectioner, chunker, indexer.

## Limitations
- Answers can leave out facts, especially facts spread across a filing.
- The dev set is small and was used to make choices, so scores are optimistic.
- Gold answers and review were AI-assisted.
- Six companies, fiscal years 2023 to 2025. Not investment advice.
