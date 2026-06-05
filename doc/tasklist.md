# Tasklist — итерационный план

Правило проекта: одна итерация должна завершаться отдельным проверяемым результатом.

## Прогресс

| Итерация | Результат | Статус | Проверка |
|---:|---|:---:|---|
| 0 | Каркас проекта и окружение | ✅ | `uv sync` |
| 1 | Raw dataset из 1600 записей | ✅ | проверка JSON и количества записей |
| 2 | Ingestion в `documents.jsonl` | ✅ | `uv run python scripts/ingest.py` |
| 3 | Chunking с overlap | ✅ | `uv run pytest tests/test_chunking.py -v` |
| 4 | Hybrid TF-IDF index | ✅ | `uv run python scripts/build_index.py` |
| 5 | Cosine top-k retrieval | ✅ | `uv run python scripts/check_retrieval.py` |
| 6 | Grounded demo-answer и отказ | ✅ | `uv run python scripts/check_generator.py` |
| 7 | Streamlit UI и источники | ✅ | `uv run streamlit run app/main.py` |
| 8 | Тесты, README и логи | ✅ | `uv run pytest tests/ -v` |

**Текущая итерация:** 8  
**Готовность MVP:** 9/9 итераций завершены.

## Итерация 0 — Scaffold

- Создать `pyproject.toml`, `.gitignore`, базовые папки и `app/config.py`.
- Проверка: `uv sync` и `uv run python -c "import app.config"`.

## Итерация 1 — Demo data

- Подготовить `data/raw/datasets.json`.
- Зафиксировать источник, лицензию и схему в `doc/DATA.md`.
- Проверка: JSON читается, массив `datasets` содержит 1600 записей, ID уникальны.

## Итерация 2 — Ingestion

- Валидировать обязательные поля и уникальность ID.
- Создать `data/processed/documents.jsonl`.
- Проверка: `uv run python scripts/ingest.py`.

## Итерация 3 — Chunking

- Реализовать ограничение размера и overlap без разрезания слов.
- Сохранить метаданные документов в чанках.
- Проверка: `uv run pytest tests/test_chunking.py -v`.

## Итерация 4 — Index

- Обучить word + character TF-IDF.
- Сохранить vectorizer, matrix, chunks и manifest.
- Проверка: `uv run python scripts/build_index.py`.

## Итерация 5 — Retrieval

- Реализовать cosine top-k, module boost и deduplication по `doc_id`.
- Проверка: `uv run python scripts/check_retrieval.py`.

## Итерация 6 — Demo answer

- Формировать ответ только по retrieved chunks.
- Добавить отказ по порогу релевантности.
- Проверка: `uv run python scripts/check_generator.py`.

## Итерация 7 — Streamlit UI

- Реализовать поле вопроса, настройки top-k и порога, ответ и раскрывающиеся источники.
- Проверка: `uv run streamlit run app/main.py`.

## Итерация 8 — Tests and README

- Добавить тесты всех ключевых компонентов и дополнительный тест typo tolerance.
- Добавить reproducible README и фактические логи.
- Проверка: `uv run pytest tests/ -v`.

## Критерии завершения MVP

- Все итерации отмечены как завершённые.
- 1600 raw documents и более 1000 chunks.
- Три положительных demo-вопроса и один отказ.
- UI показывает `doc_id`, score и текст.
- Все тесты проходят на чистом окружении.
