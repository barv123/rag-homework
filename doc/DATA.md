# Данные

## Назначение репозитория

Корпус используется для демонстрации полного RAG-pipeline на текстовых описаниях стандартной библиотеки Python: ingestion, chunking, indexing, retrieval, grounded answer и UI.

## Источник данных

Основной источник — docstrings из исходных файлов стандартной библиотеки Python. Материалы Python распространяются по Python Software Foundation License:

- документация лицензии: https://docs.python.org/3/license.html
- официальный репозиторий CPython: https://github.com/python/cpython

## Подготовка

`scripts/prepare_data.py` обходит исходные `.py`-файлы локальной стандартной библиотеки и разбирает их через `ast`, не импортируя модули. Это исключает побочные эффекты исполнения. Извлекаются docstrings публичных модулей, классов и функций длиной не менее 80 символов.

В начало корпуса добавлены 30 коротких curated descriptions для однозначных demo-сценариев. Они описывают те же объекты стандартной библиотеки и содержат ссылки на официальную документацию.

## Что индексируем

В поисковый текст включаются:

- `title` — имя модуля, класса или функции;
- `module`;
- `keywords`;
- `text` — docstring или краткое описание.

Служебные и приватные модули, тесты, `site-packages`, `tkinter`, `idlelib`, `ensurepip` и `venv` не включаются.

## Что не индексируем

- сторонние PyPI-пакеты;
- исполняемый код функций;
- полные HTML-страницы документации;
- пользовательские данные;
- секреты и локальные настройки.

## Объём

- 1600 документов в `data/raw/datasets.json`;
- после chunking — более 1000 чанков;
- raw dataset хранится в репозитории и доступен без внешней загрузки.

## Схема

Корневой объект содержит metadata и массив `datasets`:

```json
{
  "metadata": {
    "name": "Python standard library docstrings",
    "license": "Python Software Foundation License"
  },
  "datasets": [
    {
      "doc_id": "curated-0001",
      "title": "json.dumps",
      "module": "json",
      "kind": "function",
      "keywords": ["serialize", "JSON string"],
      "source": "https://docs.python.org/3/library/json.html",
      "text": "..."
    }
  ]
}
```

## Ограничения

- Raw corpus отражает версию Python, на которой он был подготовлен.
- Docstrings короче и менее подробны, чем полные страницы документации.
- 30 curated descriptions являются ручной нормализацией официальных сведений и отмечены ID `curated-*`.
- Проект использует лексический индекс, поэтому глубокие семантические перефразировки могут находиться хуже.
