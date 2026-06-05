from __future__ import annotations

from app.config import MAX_ANSWER_CHARS, MIN_SCORE, TOP_K
from app.prompts import ANSWER_INTRO, NEGATIVE_HINTS, REFUSAL_MESSAGE


def _looks_out_of_domain(query: str) -> bool:
    lowered = (query or "").lower()
    return any(word in lowered for word in NEGATIVE_HINTS)


def generate_answer(
    query: str,
    retriever,
    top_k: int = TOP_K,
    min_score: float = MIN_SCORE,
) -> dict:
    """Return an extractive demo answer grounded only in retrieved chunks."""
    results = retriever.search(query, top_k=top_k)
    best_score = results[0]["score"] if results else 0.0

    if _looks_out_of_domain(query) or not results or best_score < min_score:
        return {
            "answer": REFUSAL_MESSAGE,
            "refused": True,
            "best_score": best_score,
            "sources": results,
        }

    relative_cutoff = max(min_score * 0.75, best_score * 0.60)
    selected = [result for result in results[:2] if result["score"] >= relative_cutoff]
    snippets: list[str] = []
    used = 0
    for source in selected:
        title = source.get("title") or source.get("module") or source.get("doc_id")
        text = source.get("text", "").strip()
        remaining = MAX_ANSWER_CHARS - used
        if remaining <= 0:
            break
        excerpt = text[:remaining].rstrip()
        snippets.append(f"**{title}** — {excerpt}")
        used += len(excerpt)

    answer = ANSWER_INTRO + "\n\n" + "\n\n".join(snippets)
    return {
        "answer": answer,
        "refused": False,
        "best_score": best_score,
        "sources": results,
    }
