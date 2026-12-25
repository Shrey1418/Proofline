import sys

from filings_rag.components.evaluate import clean
from filings_rag.components.indexer import load_chunks

ticker, year, word = sys.argv[1], int(sys.argv[2]), clean(sys.argv[3])

for chunk in load_chunks():
    text = clean(chunk["text"])
    if chunk["ticker"] == ticker and chunk["fiscal_year"] == year and word in text:
        start = text.find(word)
        print(f"\n{chunk['id']} (Item {chunk['item']})")
        print(text[max(start - 200, 0) : start + 300])