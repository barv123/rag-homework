from __future__ import annotations

import ast
import json
import sysconfig
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "raw" / "datasets.json"
TARGET_RECORDS = 1600

CURATED = [
    ("json.dumps", "json", "function", ["serialize", "JSON string"], "json.dumps serializes a Python object and returns the JSON document as a str. Unlike json.dump, it does not write to an already opened file-like object."),
    ("json.dump", "json", "function", ["serialize", "JSON file"], "json.dump serializes a Python object as JSON and writes it to a file-like object. Unlike json.dumps, it returns no JSON string for later use."),
    ("json.loads", "json", "function", ["deserialize", "JSON string"], "json.loads parses a JSON document supplied as str, bytes, or bytearray and returns the corresponding Python object."),
    ("json.load", "json", "function", ["deserialize", "JSON file"], "json.load reads a JSON document from a file-like object and returns the corresponding Python object."),
    ("pathlib.Path.exists", "pathlib", "method", ["path", "exists", "filesystem"], "Path.exists returns True when the path points to an existing file or directory. It returns False when the target does not exist or is a broken symbolic link."),
    ("pathlib.Path.read_text", "pathlib", "method", ["read", "text file"], "Path.read_text opens a file in text mode, reads its contents, closes the file, and returns the contents as a string."),
    ("pathlib.Path.write_text", "pathlib", "method", ["write", "text file"], "Path.write_text opens a file in text mode, writes the supplied string, closes the file, and returns the number of characters written."),
    ("collections.Counter", "collections", "class", ["counter", "frequency", "multiset"], "collections.Counter is a dict subclass for counting hashable objects. Elements are stored as dictionary keys and their counts are stored as dictionary values."),
    ("collections.defaultdict", "collections", "class", ["default factory", "dictionary"], "collections.defaultdict is a dict subclass that calls a default_factory to supply missing values when a key is accessed through __getitem__."),
    ("datetime.date.today", "datetime", "method", ["current date", "today"], "date.today returns the current local date. The result is a date object without time-of-day information."),
    ("datetime.timedelta", "datetime", "class", ["duration", "date arithmetic"], "timedelta represents a duration: the difference between two date, time, or datetime instances, resolved to microseconds."),
    ("re.search", "re", "function", ["regular expression", "first match"], "re.search scans through a string and returns a match object for the first location where the regular expression matches, or None if there is no match."),
    ("re.findall", "re", "function", ["regular expression", "all matches"], "re.findall returns all non-overlapping matches of a regular expression in a string as a list of strings or tuples."),
    ("os.getenv", "os", "function", ["environment variable"], "os.getenv returns the value of an environment variable. If the variable is absent, it returns the provided default value, which is None by default."),
    ("os.path.join", "os.path", "function", ["path", "join"], "os.path.join combines one or more path components using the operating system's path separator."),
    ("csv.DictReader", "csv", "class", ["CSV", "dictionary"], "csv.DictReader reads CSV rows and returns each row as a dictionary whose keys normally come from the first row of the input."),
    ("sqlite3.connect", "sqlite3", "function", ["SQLite", "database"], "sqlite3.connect opens a connection to an SQLite database file. Using ':memory:' creates a database that exists only in memory."),
    ("itertools.chain", "itertools", "function", ["iterator", "combine"], "itertools.chain creates an iterator that returns elements from the first iterable until exhausted, then continues with each following iterable."),
    ("functools.lru_cache", "functools", "decorator", ["cache", "memoization"], "functools.lru_cache wraps a function with a memoizing cache that saves recent calls and can reuse their results."),
    ("statistics.mean", "statistics", "function", ["average", "mean"], "statistics.mean calculates the arithmetic mean of numeric data by dividing the sum of values by the number of values."),
    ("random.choice", "random", "function", ["random", "sequence"], "random.choice returns a randomly selected element from a non-empty sequence."),
    ("argparse.ArgumentParser", "argparse", "class", ["command line", "arguments"], "ArgumentParser creates a command-line parser, defines expected arguments, and converts command-line strings into Python values."),
    ("logging.basicConfig", "logging", "function", ["logging", "configuration"], "logging.basicConfig performs basic configuration of the logging system, usually by creating a StreamHandler with a default formatter."),
    ("shutil.copy", "shutil", "function", ["copy", "file"], "shutil.copy copies file data and permission mode to another file or directory. It returns the path to the newly created file."),
    ("tempfile.TemporaryDirectory", "tempfile", "class", ["temporary directory"], "TemporaryDirectory safely creates a temporary directory and removes it with its contents when the context manager exits or cleanup is called."),
    ("subprocess.run", "subprocess", "function", ["process", "command"], "subprocess.run executes a command, waits for it to finish, and returns a CompletedProcess instance. check=True raises an exception for a non-zero exit code."),
    ("threading.Thread", "threading", "class", ["thread", "concurrency"], "threading.Thread represents activity that runs in a separate thread. Call start to begin and join to wait for completion."),
    ("asyncio.run", "asyncio", "function", ["async", "coroutine", "event loop"], "asyncio.run executes a coroutine, manages a new event loop for it, finalizes asynchronous generators, and closes the loop."),
    ("dataclasses.dataclass", "dataclasses", "decorator", ["data class", "generated methods"], "dataclass is a class decorator that examines annotated fields and can generate methods such as __init__, __repr__, and __eq__."),
    ("hashlib.sha256", "hashlib", "function", ["hash", "SHA-256"], "hashlib.sha256 creates a SHA-256 hash object. Feed bytes with update and call hexdigest to obtain the hexadecimal digest."),
]


def clean(text: str) -> str:
    return " ".join((text or "").split())


def curated_records() -> list[dict]:
    records = []
    for number, (title, module, kind, keywords, text) in enumerate(CURATED, start=1):
        records.append({
            "doc_id": f"curated-{number:04d}",
            "title": title,
            "module": module,
            "kind": kind,
            "keywords": keywords,
            "source": f"https://docs.python.org/3/library/{module.split('.')[0]}.html",
            "text": text,
        })
    return records


def extracted_records(limit: int) -> list[dict]:
    stdlib = Path(sysconfig.get_paths()["stdlib"])
    records: list[dict] = []
    excluded = {"test", "tests", "site-packages", "idlelib", "tkinter", "ensurepip", "venv"}

    for path in sorted(stdlib.rglob("*.py")):
        if any(part in excluded or part.startswith("test_") for part in path.parts):
            continue
        try:
            source = path.read_text(encoding="utf-8", errors="ignore")
            tree = ast.parse(source)
        except (OSError, SyntaxError):
            continue

        relative = path.relative_to(stdlib).with_suffix("")
        parts = list(relative.parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        module = ".".join(parts)
        if not module or any(part.startswith("_") for part in parts):
            continue

        candidates = []
        module_doc = clean(ast.get_docstring(tree, clean=True) or "")
        if len(module_doc) >= 80:
            candidates.append((module, "module", module_doc))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name.startswith("_"):
                    continue
                doc = clean(ast.get_docstring(node, clean=True) or "")
                if len(doc) < 80:
                    continue
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                candidates.append((f"{module}.{node.name}", kind, doc))

        for title, kind, text in candidates:
            number = len(records) + 1
            records.append({
                "doc_id": f"stdlib-{number:05d}",
                "title": title,
                "module": module,
                "kind": kind,
                "keywords": [module.split(".")[0], kind],
                "source": f"https://github.com/python/cpython/blob/3.13/Lib/{relative.as_posix()}.py",
                "text": text[:2400],
            })
            if len(records) >= limit:
                return records
    return records


def main() -> None:
    curated = curated_records()
    extracted = extracted_records(TARGET_RECORDS - len(curated))
    records = curated + extracted
    payload = {
        "metadata": {
            "name": "Python standard library docstrings",
            "records": len(records),
            "license": "Python Software Foundation License",
            "source": "https://github.com/python/cpython",
        },
        "datasets": records,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared {len(records)} records -> {OUTPUT}")


if __name__ == "__main__":
    main()
