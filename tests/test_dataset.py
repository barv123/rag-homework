import json

from app.config import RAW_DATA_PATH


def records():
    payload = json.loads(RAW_DATA_PATH.read_text(encoding="utf-8"))
    return payload["datasets"]


def test_dataset_has_more_than_one_thousand_records():
    assert len(records()) >= 1000


def test_dataset_ids_are_unique():
    ids = [record["doc_id"] for record in records()]
    assert len(ids) == len(set(ids))


def test_curated_demo_records_exist():
    titles = {record["title"] for record in records()}
    assert {"json.dumps", "pathlib.Path.exists", "collections.Counter"} <= titles


def test_dataset_records_have_sources():
    assert all(record.get("source") for record in records())


def test_extracted_modules_are_public():
    modules = [record.get("module", "") for record in records() if record["doc_id"].startswith("stdlib-")]
    assert all(not any(part.startswith("_") for part in module.split(".")) for module in modules)
