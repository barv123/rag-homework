from __future__ import annotations

import json
import pickle
import re
from pathlib import Path

import numpy as np
from scipy import sparse
from sklearn.metrics.pairwise import cosine_similarity

from app.config import CHUNKS_PATH, MATRIX_PATH, TOP_K, VECTORIZER_PATH
from app.indexer import searchable_text

_QUERY_ALIASES = {
    "джсон": "json",
    "json строк": "json string",
    "сериализ": "serialize",
    "десериализ": "deserialize",
    "путь существует": "path exists pathlib",
    "проверить путь": "path exists pathlib",
    "счётчик": "counter collections",
    "счетчик": "counter collections",
    "словарь по умолчанию": "defaultdict collections",
    "текущая дата": "date today datetime",
    "регулярное выражение": "regular expression re",
}


def normalize_query(query: str) -> str:
    normalized = re.sub(r"\s+", " ", (query or "").strip().lower())
    additions = [english for russian, english in _QUERY_ALIASES.items() if russian in normalized]
    if additions:
        normalized = normalized + " " + " ".join(additions)
    return normalized


class TfidfRetriever:
    def __init__(self, vectorizer, matrix, chunks: list[dict]):
        if matrix.shape[0] != len(chunks):
            raise ValueError("Index matrix and chunk metadata have different lengths")
        self.vectorizer = vectorizer
        self.matrix = matrix
        self.chunks = chunks

    @classmethod
    def from_files(
        cls,
        vectorizer_path: Path = VECTORIZER_PATH,
        matrix_path: Path = MATRIX_PATH,
        chunks_path: Path = CHUNKS_PATH,
    ) -> "TfidfRetriever":
        missing = [p for p in (vectorizer_path, matrix_path, chunks_path) if not p.exists()]
        if missing:
            names = ", ".join(str(p) for p in missing)
            raise FileNotFoundError(f"Index is not built. Missing: {names}")
        with vectorizer_path.open("rb") as file:
            vectorizer = pickle.load(file)
        matrix = sparse.load_npz(matrix_path)
        chunks = [json.loads(line) for line in chunks_path.read_text(encoding="utf-8").splitlines() if line]
        return cls(vectorizer, matrix, chunks)

    @classmethod
    def from_chunks(cls, chunks: list[dict]) -> "TfidfRetriever":
        from app.indexer import build_index

        vectorizer, matrix = build_index(chunks)
        return cls(vectorizer, matrix, chunks)

    def search(self, query: str, top_k: int = TOP_K) -> list[dict]:
        query = normalize_query(query)
        if not query:
            return []
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.matrix).ravel()

        # Small metadata boost when a module name is explicitly present.
        lowered = query.lower()
        boosted = similarities.copy()
        for index, chunk in enumerate(self.chunks):
            module = chunk.get("module", "").lower()
            root_module = module.split(".")[0] if module else ""
            if root_module and re.search(rf"\b{re.escape(root_module)}\b", lowered):
                boosted[index] += 0.06

        top_k = max(1, min(int(top_k), len(self.chunks)))
        ranked_indices = np.argsort(boosted)[::-1]
        results = []
        seen_doc_ids: set[str] = set()
        seen_titles: set[str] = set()
        for index in ranked_indices:
            chunk = dict(self.chunks[int(index)])
            doc_id = str(chunk.get("doc_id", ""))
            title = str(chunk.get("title", "")).strip().lower()
            if doc_id in seen_doc_ids or (title and title in seen_titles):
                continue
            seen_doc_ids.add(doc_id)
            if title:
                seen_titles.add(title)
            chunk["score"] = float(min(boosted[index], 1.0))
            chunk["cosine_score"] = float(similarities[index])
            results.append(chunk)
            if len(results) >= top_k:
                break
        return results
