"""Rebuild only the SFT training set (tasks/sft_train.jsonl), keeping the eval tasks.

build-tasks spends hours checking human solutions for the eval set. The training set needs
none of that, so it can be redrawn alone, e.g. with more solutions per problem
(tasks.train_solutions).
"""
from __future__ import annotations

import random
import sqlite3
from pathlib import Path

from tqdm import tqdm

from .. import prompts
from ..io import read_jsonl, write_jsonl
from .codenet import _accepted_py3, _shingles
from .statement import is_usable, to_text


def rebuild_train(db_path: Path, out: Path, cfg) -> None:
    T = cfg.tasks
    rng = random.Random(T.seed)
    db = sqlite3.connect(db_path)
    counts = dict(db.execute(
        "SELECT pid, COUNT(DISTINCT user) FROM meta WHERE status='Accepted' GROUP BY pid").fetchall())
    evals = list(read_jsonl(out / "eval.jsonl"))
    eval_ids = {c["task_id"] for c in evals}
    eval_sh = [_shingles(c["statement"]) for c in evals]
    pool = []
    for pid, page in db.execute("SELECT pid, html FROM problem ORDER BY pid").fetchall():
        if counts.get(pid, 0) < T.train_min_human or pid in eval_ids:
            continue
        text = to_text(page)
        if is_usable(page, text) and len(text) <= T.max_statement_chars:
            pool.append({"task_id": pid, "kind": "py", "statement": text})
    rng.shuffle(pool)
    train, dropped = [], 0
    for p in tqdm(pool, desc="train problems"):
        if len(train) >= T.n_train:
            break
        s = _shingles(p["statement"])
        if any(len(s & e) > 0.5 * min(len(s), len(e)) for e in eval_sh):
            dropped += 1
            continue
        sols = _accepted_py3(db, p["task_id"], T.max_solution_chars, rng)[: T.train_solutions]
        if sols:
            train.append((p, sols))
    rows = [{"task_id": p["task_id"], "messages": prompts.messages(p),
             "response": prompts.response(p, s["code"])}
            for p, sols in train for s in sols]
    write_jsonl(out / "sft_train.jsonl", rows)
    print(f"train problems: {len(train)} ({len(rows)} examples, up to {T.train_solutions} per problem), "
          f"{dropped} near-duplicates of eval dropped")
