from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Iterable

from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion


def searchable_text(chunk: dict) -> str:
    keywords = " ".join(chunk.get("keywords", []))
    return " ".join(
        value
        for value in [chunk.get("module", ""), chunk.get("title", ""), keywords, chunk.get("text", "")]
        if value
    )


def make_vectorizer() -> FeatureUnion:
    """Hybrid word + character TF-IDF; char n-grams improve typo tolerance."""
    return FeatureUnion(
        [
            (
                "word",
                TfidfVectorizer(
                    lowercase=True,
                    ngram_range=(1, 2),
                    min_df=1,
                    max_df=0.98,
                    sublinear_tf=True,
                    strip_accents="unicode",
                    stop_words="english",
                ),
            ),
            (
                "char",
                TfidfVectorizer(
                    lowercase=True,
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=1,
                    max_features=45000,
                    sublinear_tf=True,
                    strip_accents="unicode",
                ),
            ),
        ],
        transformer_weights={"word": 1.0, "char": 0.4},
    )


def build_index(chunks: Iterable[dict]):
    chunks = list(chunks)
    if not chunks:
        raise ValueError("Cannot build an index without chunks")
    vectorizer = make_vectorizer()
    texts = [searchable_text(chunk) for chunk in chunks]
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def save_index(
    vectorizer,
    matrix,
    chunks: list[dict],
    vectorizer_path: Path,
    matrix_path: Path,
    chunks_path: Path,
    manifest_path: Path,
) -> None:
    vectorizer_path.parent.mkdir(parents=True, exist_ok=True)
    chunks_path.parent.mkdir(parents=True, exist_ok=True)

    with vectorizer_path.open("wb") as file:
        pickle.dump(vectorizer, file)
    sparse.save_npz(matrix_path, matrix)
    with chunks_path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    manifest_path.write_text(
        json.dumps(
            {
                "documents_or_chunks": len(chunks),
                "features": int(matrix.shape[1]),
                "retrieval": "hybrid word and character TF-IDF",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
