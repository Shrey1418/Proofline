from filings_rag.components.chunker import chunk_text


def test_chunk_text_respects_size_and_overlaps():
    lines = [f"line{number} " + "word " * 40 for number in range(20)]
    text = "Table of Contents\n" + "\n".join(lines)
    chunks = chunk_text(text, size=500, overlap=100)
    assert len(chunks) > 1
    assert all(len(chunk) <= 500 for chunk in chunks)
    assert "Table of Contents" not in chunks[0]
    assert chunks[1].split("\n")[0] in chunks[0]
    assert "line19" in chunks[-1]