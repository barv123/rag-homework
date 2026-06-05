from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.chunker import chunk_documents
from app.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    CHUNKS_PATH,
    DOCUMENTS_PATH,
    MANIFEST_PATH,
    MATRIX_PATH,
    VECTORIZER_PATH,
)
from app.indexer import build_index, save_index
from scripts.ingest import load_raw_data, write_jsonl


def main() -> None:
    documents = load_raw_data()
    write_jsonl(documents, DOCUMENTS_PATH)
    chunks = chunk_documents(documents, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
    vectorizer, matrix = build_index(chunks)
    save_index(
        vectorizer,
        matrix,
        chunks,
        VECTORIZER_PATH,
        MATRIX_PATH,
        CHUNKS_PATH,
        MANIFEST_PATH,
    )
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Features: {matrix.shape[1]}")
    print("Index saved to: data/index")


if __name__ == "__main__":
    main()
