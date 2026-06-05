from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.generator import generate_answer
from app.retriever import TfidfRetriever

QUESTIONS = [
    "What is the difference between json.dump and json.dumps?",
    "How can I check whether a path exists with pathlib?",
    "What does collections.Counter do?",
    "Как приготовить борщ?",
]


def main() -> None:
    retriever = TfidfRetriever.from_files()
    for question in QUESTIONS:
        result = generate_answer(question, retriever)
        print("=" * 80)
        print("QUESTION:", question)
        print("REFUSED:", result["refused"])
        print("BEST SCORE:", round(result["best_score"], 3))
        print(result["answer"])
        for source in result["sources"][:3]:
            print(f'  source: {source["doc_id"]} score={source["score"]:.3f}')


if __name__ == "__main__":
    main()
