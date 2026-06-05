# Vision

## Технологии

- Python 3.10+;
- `scikit-learn` для TF-IDF и cosine similarity;
- `scipy` для хранения разреженной матрицы;
- Streamlit для пользовательского интерфейса;
- pytest для автоматических проверок;
- `uv` для воспроизводимого окружения.

## Как строится индекс

1. `scripts/ingest.py` валидирует `datasets.json` и создаёт `documents.jsonl`.
2. `app/chunker.py` делит документы на overlapping chunks.
3. `app/indexer.py` объединяет word-level и character-level TF-IDF через `FeatureUnion`.
4. `scripts/build_index.py` сохраняет vectorizer, sparse matrix, metadata чанков и manifest.

## Как работает поиск

Запрос нормализуется и при необходимости расширяется короткими bilingual aliases. Вектор запроса сравнивается с матрицей чанков по cosine similarity. Для явно названного модуля применяется небольшой metadata boost. В итоговый top-k не включаются повторные чанки одного документа.

## Ответ

`app/generator.py` формирует extractive-ответ только из найденных фрагментов. При score ниже порога или при вопросе вне домена возвращается явный отказ.

## Границы MVP

В MVP не используются:

- внешняя генеративная LLM;
- embeddings и vector database;
- reranker;
- автоматическое обновление корпуса;
- ответы по сторонним библиотекам и общим темам.

## Запуск

```powershell
uv sync
uv run python scripts/build_index.py
uv run streamlit run app/main.py
```

## Критерий готовности

Индекс строится без ошибок, UI показывает ответ и источники, demo-проверки проходят, negative-вопрос получает отказ, тесты green.
