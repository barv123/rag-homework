from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import DOCUMENTS_PATH, RAW_DATA_PATH

REQUIRED_FIELDS = {"doc_id", "title", "text"}


def load_raw_data(path: Path = RAW_DATA_PATH) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("datasets"), list):
        raise ValueError("datasets.json must contain an object with a datasets array")
    data = payload["datasets"]

    documents: list[dict] = []
    seen_ids: set[str] = set()
    for number, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Record {number} is not an object")
        missing = REQUIRED_FIELDS - item.keys()
        if missing:
            raise ValueError(f"Record {number} misses fields: {sorted(missing)}")
        doc_id = str(item["doc_id"]).strip()
        text = str(item["text"]).strip()
        title = str(item["title"]).strip()
        if not doc_id or not title or not text:
            raise ValueError(f"Record {number} has an empty required field")
        if doc_id in seen_ids:
            raise ValueError(f"Duplicate doc_id: {doc_id}")
        seen_ids.add(doc_id)
        documents.append(
            {
                "doc_id": doc_id,
                "title": title,
                "text": text,
                "module": str(item.get("module", "")),
                "kind": str(item.get("kind", "")),
                "keywords": list(item.get("keywords", [])),
                "source": str(item.get("source", "")),
            }
        )
    return documents


def write_jsonl(documents: list[dict], path: Path = DOCUMENTS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        for document in documents:
            file.write(json.dumps(document, ensure_ascii=False) + "\n")


def main() -> None:
    documents = load_raw_data()
    write_jsonl(documents)
    print(f"Ingested {len(documents)} documents -> {DOCUMENTS_PATH}")


if __name__ == "__main__":
    main()
