from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.retriever import TfidfRetriever

QUESTIONS = [
    "What is the difference between json.dump and json.dumps?",
    "How can I check whether a path exists with pathlib?",
    "What does collections.Counter do?",
]


def main() -> None:
    retriever = TfidfRetriever.from_files()
    for question in QUESTIONS:
        print(f"\nQUESTION: {question}")
        for result in retriever.search(question, top_k=3):
            print(f'- score={result["score"]:.3f} doc_id={result["doc_id"]} title={result["title"]}')


if __name__ == "__main__":
    main()
