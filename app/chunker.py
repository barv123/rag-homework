from __future__ import annotations

import re
from typing import Iterable

_WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Collapse repeated whitespace while preserving readable text."""
    return _WHITESPACE_RE.sub(" ", text or "").strip()


def split_text(text: str, chunk_size: int = 650, overlap: int = 90) -> list[str]:
    """Split text into overlapping word chunks without cutting words."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must satisfy 0 <= overlap < chunk_size")

    clean = normalize_text(text)
    if not clean:
        return []
    if len(clean) <= chunk_size:
        return [clean]

    words = clean.split(" ")
    chunks: list[str] = []
    start = 0

    while start < len(words):
        end = start
        length = 0
        while end < len(words):
            extra = len(words[end]) + (1 if end > start else 0)
            if length + extra > chunk_size and end > start:
                break
            length += extra
            end += 1

        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(words):
            break

        overlap_chars = 0
        new_start = end
        while new_start > start and overlap_chars < overlap:
            new_start -= 1
            overlap_chars += len(words[new_start]) + 1
        start = max(new_start, start + 1)

    return chunks


def chunk_documents(
    documents: Iterable[dict],
    chunk_size: int = 650,
    overlap: int = 90,
) -> list[dict]:
    """Convert validated documents into chunk records with metadata."""
    chunks: list[dict] = []
    for document in documents:
        parts = split_text(document["text"], chunk_size=chunk_size, overlap=overlap)
        for number, part in enumerate(parts):
            chunks.append(
                {
                    "chunk_id": f'{document["doc_id"]}-c{number}',
                    "doc_id": document["doc_id"],
                    "chunk_no": number,
                    "title": document.get("title", ""),
                    "module": document.get("module", ""),
                    "kind": document.get("kind", ""),
                    "keywords": document.get("keywords", []),
                    "source": document.get("source", ""),
                    "text": part,
                }
            )
    return chunks
