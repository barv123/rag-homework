from app.retriever import TfidfRetriever, normalize_query


def sample_chunks():
    return [
        {"chunk_id": "1-c0", "doc_id": "1", "title": "json.dumps", "module": "json", "kind": "function", "keywords": ["serialize"], "source": "docs", "text": "json.dumps serializes a Python object and returns a JSON string."},
        {"chunk_id": "2-c0", "doc_id": "2", "title": "pathlib.Path.exists", "module": "pathlib", "kind": "method", "keywords": ["path exists"], "source": "docs", "text": "Path.exists returns True if a path exists."},
        {"chunk_id": "3-c0", "doc_id": "3", "title": "collections.Counter", "module": "collections", "kind": "class", "keywords": ["frequency"], "source": "docs", "text": "Counter counts hashable objects and stores frequencies."},
    ]


def test_json_query_retrieves_json_document():
    retriever = TfidfRetriever.from_chunks(sample_chunks())
    result = retriever.search("serialize object to json string", top_k=1)[0]
    assert result["module"] == "json"


def test_pathlib_query_retrieves_exists():
    retriever = TfidfRetriever.from_chunks(sample_chunks())
    result = retriever.search("check whether a path exists with pathlib", top_k=1)[0]
    assert result["title"] == "pathlib.Path.exists"


def test_character_ngrams_tolerate_small_typo():
    retriever = TfidfRetriever.from_chunks(sample_chunks())
    result = retriever.search("jsn dums serialize", top_k=1)[0]
    assert result["module"] == "json"


def test_russian_alias_expands_query():
    assert "path exists pathlib" in normalize_query("Как проверить путь существует?")


def test_search_deduplicates_documents():
    chunks = sample_chunks() + [
        {"chunk_id": "1-c1", "doc_id": "1", "title": "json.dumps", "module": "json", "kind": "function", "keywords": ["serialize"], "source": "docs", "text": "Another chunk about serializing JSON strings."}
    ]
    results = TfidfRetriever.from_chunks(chunks).search("json serialize string", top_k=4)
    ids = [result["doc_id"] for result in results]
    titles = [result["title"] for result in results]
    assert len(ids) == len(set(ids))
    assert len(titles) == len(set(titles))
