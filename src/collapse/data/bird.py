"""BIRD dev as the SQL control: one right answer, so convergence should be harmless.

BIRD's train databases are ~30 GB, so we split the 11 dev databases instead: questions from
`train_dbs` databases are the SFT set, the rest are evaluation. No database is in both.
"""
from __future__ import annotations

import json
import random
import sqlite3
import time
import urllib.request
import zipfile
from pathlib import Path

from .. import prompts
from ..execute import run_many
from ..io import write_jsonl

URL = "https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip"
TRAIN_DBS = ["california_schools", "card_games", "codebase_community", "european_football_2", "financial"]


def download(out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    if (out / "DONE").exists():
        return out
    z = out / "dev.zip"
    if not z.exists():
        print("downloading BIRD dev (350 MB)")
        urllib.request.urlretrieve(URL, z)
    with zipfile.ZipFile(z) as f:
        f.extractall(out)
    if not list(out.rglob("*.sqlite")):
        for inner in out.rglob("dev_databases.zip"):
            with zipfile.ZipFile(inner) as f:
                f.extractall(inner.parent)
    (out / "DONE").touch()
    return out


def _databases(root: Path) -> dict[str, Path]:
    return {p.stem: p for p in root.rglob("*.sqlite") if "__MACOSX" not in p.parts}


def schema(db: Path) -> str:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL").fetchall()
    con.close()
    return "\n\n".join(r[0].strip() + ";" for r in rows)


def build(root: Path, out: Path, cfg) -> None:
    root = download(root)
    dev = json.loads(next(p for p in root.rglob("dev.json") if "__MACOSX" not in p.parts).read_text())
    dbs = _databases(root)
    schemas = {k: schema(v) for k, v in dbs.items()}
    rows = []
    for i, q in enumerate(dev):
        if q["db_id"] not in dbs:
            continue
        rows.append({"task_id": f"bird{q.get('question_id', i):04d}", "kind": "sql", "db_id": q["db_id"],
                     "question": q["question"], "evidence": q.get("evidence", ""),
                     "schema": schemas[q["db_id"]], "gold": q["SQL"]})
    rng = random.Random(cfg.bird.seed)
    train = [r for r in rows if r["db_id"] in TRAIN_DBS]
    evals = [r for r in rows if r["db_id"] not in TRAIN_DBS]
    rng.shuffle(evals)
    evals = evals[: cfg.bird.n_eval]
    write_jsonl(out / "sql_eval.jsonl", evals)
    write_jsonl(out / "sql_train.jsonl", [
        {"task_id": r["task_id"], "messages": prompts.messages(r), "response": prompts.response(r, r["gold"])}
        for r in train])
    print(f"BIRD: {len(evals)} eval questions, {len(train)} SFT examples")


# ---------------------------------------------------------------- execution

_ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
            getattr(sqlite3, "SQLITE_RECURSIVE", 33)}


def _deny_writes(action, *_):
    return sqlite3.SQLITE_OK if action in _ALLOWED else sqlite3.SQLITE_DENY


def run_sql(db: Path, sql: str, timeout: float = 30.0):
    """Result rows as a frozenset (BIRD's metric), or None on error/timeout."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, check_same_thread=False)
    con.set_authorizer(_deny_writes)
    deadline = time.monotonic() + timeout
    con.set_progress_handler(lambda: int(time.monotonic() > deadline), 10000)
    try:
        return frozenset(con.execute(sql).fetchmany(100000))
    except Exception:
        return None
    finally:
        con.close()


def judge_sql(tasks: list[dict], preds: list[str | None], bird_root: Path, cfg_exec) -> list[bool]:
    """preds[i] answers tasks[i]. The gold result of each task is computed once."""
    dbs = _databases(bird_root)
    gold = {}
    for t in {t["task_id"]: t for t in tasks}.values():
        gold[t["task_id"]] = run_sql(dbs[t["db_id"]], t["gold"])

    def one(job):
        tid, db_id, sql = job
        if not sql or gold[tid] is None:
            return False
        return run_sql(dbs[db_id], sql) == gold[tid]

    jobs = [(t["task_id"], t["db_id"], p) for t, p in zip(tasks, preds)]
    return run_many(jobs, one, cfg_exec.workers, desc="exec sql")
