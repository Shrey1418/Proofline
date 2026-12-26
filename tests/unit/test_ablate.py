from filings_rag.components.ablate import rerank, summarise


class FakeReranker:
    def rerank(self, question, documents):
        return [len(d) for d in documents]


def test_summarise_counts_hits_by_rank():
    ranking = [{"text": "other"}] * 6 + [{"text": "battery cell supply"}]
    result = summarise("x", [ranking], ["battery cell"])
    assert result["recall@5"] == 0
    assert result["recall@10"] == 1


def test_rerank_orders_by_score():
    passages = [{"text": "a"}, {"text": "aaa"}]
    assert rerank("q", passages, FakeReranker())[0]["text"] == "aaa"