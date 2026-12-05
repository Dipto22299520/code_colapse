"""JSONL helpers. Files ending in .gz are gzip; appends are safe to resume after a crash."""
from __future__ import annotations

import gzip
import json
import os
import zlib
from pathlib import Path
from typing import Iterable, Iterator


def _open(path, mode):
    path = Path(path)
    if "r" not in mode:
        path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gz":
        return gzip.open(path, mode + "t", encoding="utf-8")
    return open(path, mode, encoding="utf-8")


def read_jsonl(path) -> Iterator[dict]:
    """Yield rows. A truncated final row (killed mid-write) is skipped, not raised."""
    if not Path(path).exists():
        return
    try:
        with _open(path, "r") as f:
            for line in f:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    return
    except (EOFError, zlib.error, gzip.BadGzipFile):
        return


def write_jsonl(path, rows: Iterable[dict]) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    opener = gzip.open if Path(path).suffix == ".gz" else open
    with opener(tmp, "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def append_jsonl(path, rows: Iterable[dict]) -> None:
    with _open(path, "a") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def done_ids(path, key: str = "task_id") -> set:
    return {r[key] for r in read_jsonl(path)}


def read_json(path) -> dict:
    return json.loads(Path(path).read_text())


def write_json(path, obj) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False))
    os.replace(tmp, path)
