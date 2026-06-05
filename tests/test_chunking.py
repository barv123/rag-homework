import pytest

from app.chunker import chunk_documents, normalize_text, split_text


def test_normalize_text_collapses_whitespace():
    assert normalize_text("  hello\n   world  ") == "hello world"


def test_split_text_keeps_short_text_in_one_chunk():
    assert split_text("short text", chunk_size=50, overlap=10) == ["short text"]


def test_split_text_creates_overlapping_chunks():
    text = " ".join(f"word{i}" for i in range(80))
    chunks = split_text(text, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    assert all(chunks)
    assert all(len(chunk) <= 110 for chunk in chunks)


def test_split_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        split_text("text", chunk_size=10, overlap=10)


def test_chunk_documents_preserves_metadata():
    chunks = chunk_documents([
        {"doc_id": "1", "title": "json.dumps", "text": "A useful description", "module": "json"}
    ])
    assert chunks[0]["doc_id"] == "1"
    assert chunks[0]["module"] == "json"
    assert chunks[0]["chunk_id"] == "1-c0"
