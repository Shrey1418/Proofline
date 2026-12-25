import json

from filings_rag.components.generator import NOT_FOUND, ask, parse_reply

PASSAGES = [{"id": "A-1", "text": "x"}]


def reply(answer, citations):
    return json.dumps({"answer": answer, "citations": citations})


def test_keeps_answer_with_a_real_citation():
    got = parse_reply(reply("Yes", ["A-1", "fake"]), PASSAGES)
    assert got == {"answer": "Yes", "citations": ["A-1"]}


def test_answer_without_real_citation_is_not_found():
    assert parse_reply(reply("Yes", ["fake"]), PASSAGES) == NOT_FOUND


def test_broken_reply_is_not_found():
    assert parse_reply("not json", PASSAGES) == NOT_FOUND


def test_unknown_company_needs_no_model_call():
    assert ask("What was BMW's total revenue?", "", 2025) == NOT_FOUND