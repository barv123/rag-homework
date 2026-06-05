# RAG для поиска по стандартной библиотеке Python

Локальное приложение для поиска по текстовым описаниям модулей, классов и функций стандартной библиотеки Python. Проект демонстрирует полный pipeline: подготовку данных, ingestion, chunking, построение индекса, retrieval, формирование ответа по найденному контексту и Streamlit UI.

**Pipeline:** `datasets.json` → `documents.jsonl` → `chunks.jsonl` → hybrid TF-IDF → cosine top-k → grounded answer → Streamlit.

## Возможности

- 1600 текстовых документов из открытых материалов Python;
- word-level TF-IDF по словам и биграммам;
- character TF-IDF для устойчивости к небольшим опечаткам;
- cosine similarity и top-k retrieval;
- небольшой metadata boost при явном упоминании модуля;
- удаление повторов одного `doc_id` из выдачи;
- несколько русско-английских query aliases;
- extractive-ответ только по найденным фрагментам;
- отказ при недостаточной релевантности;
- Streamlit UI с `doc_id`, `chunk_id`, score и текстом источника;
- автоматические тесты для данных, ingestion, chunking, retrieval и generator.

## Требования

- Python 3.10+
- `uv`

Установка `uv` на Windows при необходимости:

```powershell
python -m pip install uv
```

## Запуск с нуля

```powershell
uv sync
uv run python scripts/build_index.py
uv run streamlit run app/main.py
```

После запуска открыть `http://localhost:8501`.

Raw dataset уже находится в репозитории, поэтому скачивание данных для обычного запуска не требуется.

## Проверки

```powershell
uv run pytest tests/ -v
uv run python scripts/check_retrieval.py
uv run python scripts/check_generator.py
```

Контрольные логи сохранены в [`logs/test_output.txt`](logs/test_output.txt) и [`logs/demo_output.txt`](logs/demo_output.txt).

## Demo-вопросы и фактический результат

| Вопрос | Ожидаемый результат |
|---|---|
| `What is the difference between json.dump and json.dumps?` | Найдены `json.dump` и `json.dumps`; ответ объясняет различие файла и строки |
| `How can I check whether a path exists with pathlib?` | Первый источник — `pathlib.Path.exists` |
| `What does collections.Counter do?` | Первый источник — `collections.Counter` |
| `Как приготовить борщ?` | Явный отказ без выдуманного ответа |

Результат контрольного запуска:

```text
Documents: 1600
Chunks: 1910
Tests: 22 passed
json.dump/json.dumps: answered
pathlib.Path.exists: answered
collections.Counter: answered
Как приготовить борщ?: refused
```

## Архитектура

```text
rag-homework/
├── app/
│   ├── chunker.py       # нормализация и нарезка текста
│   ├── config.py        # пути и параметры
│   ├── generator.py     # ответ и политика отказа
│   ├── indexer.py       # hybrid TF-IDF
│   ├── main.py          # Streamlit UI
│   ├── prompts.py       # тексты ответа и отказа
│   └── retriever.py     # cosine top-k и metadata boost
├── data/
│   ├── raw/datasets.json
│   ├── processed/       # генерируется
│   └── index/           # генерируется
├── doc/                 # планирование и описание данных
├── logs/                # результаты контрольного запуска
├── scripts/             # подготовка данных и проверки
├── tests/
├── IMPROVEMENTS.md
└── README.md
```

## Данные

Подробное описание источника, схемы и ограничений находится в [`doc/DATA.md`](doc/DATA.md). Короткие docstrings извлечены из исходных файлов стандартной библиотеки Python, распространяемых по Python Software Foundation License. Дополнительные сведения приведены в [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Ограничения

- Это extractive demo-answer без внешней LLM.
- Лексический поиск хуже обрабатывает глубокие смысловые перефразировки, чем embedding-модели.
- Корпус отражает версию Python, на которой был сформирован raw dataset.
- Ответы предназначены для навигации по материалам и не заменяют полную официальную документацию Python.
