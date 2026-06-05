from app.generator import generate_answer
from app.retriever import TfidfRetriever


def retriever():
    return TfidfRetriever.from_chunks([
        {"chunk_id": "1-c0", "doc_id": "1", "title": "collections.Counter", "module": "collections", "kind": "class", "keywords": ["counter frequency"], "source": "docs", "text": "Counter counts hashable objects and stores counts as dictionary values."},
        {"chunk_id": "2-c0", "doc_id": "2", "title": "json.dumps", "module": "json", "kind": "function", "keywords": ["serialize"], "source": "docs", "text": "json.dumps returns serialized JSON as a string."},
    ])


def test_generator_returns_grounded_answer_with_sources():
    result = generate_answer("What does collections.Counter do?", retriever(), min_score=0.01)
    assert result["refused"] is False
    assert "collections.Counter" in result["answer"]
    assert result["sources"]


def test_generator_refuses_obvious_negative_question():
    result = generate_answer("Как приготовить борщ?", retriever(), min_score=0.01)
    assert result["refused"] is True
    assert "нет достаточно" in result["answer"]


def test_generator_refuses_empty_query():
    result = generate_answer("", retriever(), min_score=0.01)
    assert result["refused"] is True


def test_generator_refuses_unrelated_english_question_by_score():
    result = generate_answer("How do I bake a cake?", retriever(), min_score=0.08)
    assert result["refused"] is True
