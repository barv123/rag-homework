import json

import pytest

from scripts.ingest import load_raw_data


def payload(records):
    return {"metadata": {"name": "test"}, "datasets": records}


def test_load_raw_data_validates_and_loads(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps(payload([{"doc_id": "1", "title": "Title", "text": "Text"}])), encoding="utf-8")
    documents = load_raw_data(path)
    assert documents[0]["doc_id"] == "1"


def test_load_raw_data_rejects_duplicate_ids(tmp_path):
    path = tmp_path / "data.json"
    records = [
        {"doc_id": "1", "title": "A", "text": "Text"},
        {"doc_id": "1", "title": "B", "text": "Text"},
    ]
    path.write_text(json.dumps(payload(records)), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        load_raw_data(path)


def test_load_raw_data_rejects_wrong_root_shape(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps([]), encoding="utf-8")
    with pytest.raises(ValueError, match="datasets array"):
        load_raw_data(path)
