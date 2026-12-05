"""CodeNet: one streaming pass over the 7.8 GB archive, then task selection.

ingest  -> <codenet_dir>/codenet.sqlite holding problem pages, Python metadata, Python sources
           and the derived input/output pairs. Nothing else from the archive is kept.
build   -> <root>/tasks/eval.jsonl, humans.jsonl.gz, sft_train.jsonl
"""
from __future__ import annotations

import csv
import io
import random
import re
import sqlite3
import tarfile
import urllib.request
from collections import defaultdict
from pathlib import Path

from tqdm import tqdm

from .. import prompts
from ..execute import run_many, run_python, same_output
from ..io import write_jsonl
from .statement import is_usable, sample_tests, to_text

SCHEMA = """
CREATE TABLE IF NOT EXISTS problem(pid TEXT PRIMARY KEY, html TEXT);
CREATE TABLE IF NOT EXISTS meta(sid TEXT PRIMARY KEY, pid TEXT, user TEXT, lang TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS code(sid TEXT PRIMARY KEY, pid TEXT, src TEXT);
CREATE TABLE IF NOT EXISTS io(pid TEXT, name TEXT, body TEXT, PRIMARY KEY(pid, name));
"""

# original_language values seen in CodeNet for Python 3 (CPython and PyPy).
PY3 = re.compile(r"(?i)^(python\s*\(?3|python3|pypy3|pypy\s*\(?3)")

_DESC = re.compile(r"problem_descriptions/(p\d{5})\.html$")
_META = re.compile(r"metadata/(p\d{5})\.csv$")
_CODE = re.compile(r"/data/(p\d{5})/Python/(s\d+)\.py$")
_IO = re.compile(r"derived/input_output/data/(p\d{5})/(input|output)\.txt$")


def ingest(source: str, out_dir: Path) -> Path:
    """`source` is a local .tar.gz path or a URL; the URL is streamed, never stored."""
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = out_dir / "codenet.sqlite"
    if (out_dir / "DONE").exists():
        print(f"already ingested: {db_path}")
        return db_path
    db_path.unlink(missing_ok=True)
    db = sqlite3.connect(db_path)
    db.executescript(SCHEMA)
    fh = urllib.request.urlopen(source) if "://" in source else open(source, "rb")
    counts = defaultdict(int)
    bar = tqdm(desc="archive members", unit=" files", mininterval=10)
    with tarfile.open(fileobj=fh, mode="r|gz") as tar:
        for m in tar:
            bar.update()
            if not m.isfile():
                continue
            name = m.name
            if (g := _CODE.search(name)):
                db.execute("INSERT OR REPLACE INTO code VALUES(?,?,?)",
                           (g[2], g[1], _read(tar, m)))
                counts["code"] += 1
            elif (g := _DESC.search(name)):
                db.execute("INSERT OR REPLACE INTO problem VALUES(?,?)", (g[1], _read(tar, m)))
                counts["problem"] += 1
            elif (g := _META.search(name)):
                rows = csv.DictReader(io.StringIO(_read(tar, m)))
                db.executemany("INSERT OR REPLACE INTO meta VALUES(?,?,?,?,?)", [
                    (r["submission_id"], r["problem_id"], r["user_id"], r["original_language"], r["status"])
                    for r in rows if r.get("language") == "Python"])
                counts["meta"] += 1
            elif (g := _IO.search(name)):
                db.execute("INSERT OR REPLACE INTO io VALUES(?,?,?)", (g[1], g[2], _read(tar, m)))
            if bar.n % 50000 == 0:
                db.commit()
                bar.set_postfix(counts)
    bar.close()
    db.execute("CREATE INDEX IF NOT EXISTS meta_pid ON meta(pid)")
    db.commit()
    db.close()
    (out_dir / "DONE").write_text(str(dict(counts)))
    print("ingested", dict(counts))
    return db_path


def _read(tar, member) -> str:
    return tar.extractfile(member).read().decode("utf-8", "replace")


# ---------------------------------------------------------------- task building


def _accepted_py3(db, pid: str, max_chars: int, rng: random.Random) -> list[dict]:
    """Accepted Python 3 solutions, one per user (a random one), shuffled."""
    rows = db.execute(
        "SELECT m.sid, m.user, m.lang, c.src FROM meta m JOIN code c ON c.sid = m.sid "
        "WHERE m.pid = ? AND m.status = 'Accepted'", (pid,)).fetchall()
    by_user = defaultdict(list)
    for sid, user, lang, src in rows:
        if PY3.match(lang or "") and src.strip() and len(src) <= max_chars:
            by_user[user].append({"sid": sid, "user": user, "code": src})
    sols = [rng.choice(v) for _, v in sorted(by_user.items())]
    rng.shuffle(sols)
    return sols


def _tests(db, pid: str, page: str) -> list[dict]:
    tests = sample_tests(page)
    io_rows = dict(db.execute("SELECT name, body FROM io WHERE pid = ?", (pid,)).fetchall())
    if "input" in io_rows and "output" in io_rows:
        t = {"input": io_rows["input"], "output": io_rows["output"]}
        if not any(x["input"].strip() == t["input"].strip() for x in tests):
            tests.append(t)
    return [t for t in tests if t["output"].strip()]


def _shingles(text: str, k: int = 5) -> set:
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}


def _validate_tests(cands: list[dict], cfg) -> list[dict]:
    """Keep tests that most probed human solutions pass. Drops mis-parsed samples and
    problems where several outputs are accepted (special judges)."""
    probe = 10
    jobs = [(c["task_id"], ti, si) for c in cands for ti in range(len(c["tests"]))
            for si in range(min(probe, len(c["_sols"])))]
    by = {c["task_id"]: c for c in cands}

    def run(job):
        c = by[job[0]]
        t = c["tests"][job[1]]
        st, out = run_python(c["_sols"][job[2]]["code"], t["input"], cfg.exec.timeout, cfg.exec.memory_mb)
        return st == "ok" and same_output(out, t["output"])

    res = run_many(jobs, run, cfg.exec.workers, desc="probe tests")
    ok = defaultdict(list)
    for (tid, ti, _), r in zip(jobs, res):
        ok[(tid, ti)].append(r)
    for c in cands:
        c["tests"] = [t for ti, t in enumerate(c["tests"])
                      if sum(ok[(c["task_id"], ti)]) >= cfg.tasks.test_agreement * len(ok[(c["task_id"], ti)])]
    return [c for c in cands if len(c["tests"]) >= 2]


def _filter_humans(cands: list[dict], cfg) -> None:
    """Keep the human solutions that pass the kept tests, so 'correct' means the same thing
    for humans and models."""
    from ..execute import passes

    jobs = [(c["task_id"], i) for c in cands for i in range(len(c["_sols"]))]
    by = {c["task_id"]: c for c in cands}
    res = run_many(jobs, lambda j: passes(by[j[0]]["_sols"][j[1]]["code"], by[j[0]]["tests"],
                                          cfg.exec.timeout, cfg.exec.memory_mb),
                   cfg.exec.workers, desc="check humans")
    keep = defaultdict(list)
    for (tid, i), r in zip(jobs, res):
        if r:
            keep[tid].append(by[tid]["_sols"][i])
    for c in cands:
        c["_sols"] = keep[c["task_id"]]


def build(db_path: Path, out: Path, cfg) -> None:
    T = cfg.tasks
    rng = random.Random(T.seed)
    db = sqlite3.connect(db_path)
    counts = dict(db.execute(
        "SELECT pid, COUNT(DISTINCT user) FROM meta WHERE status='Accepted' GROUP BY pid").fetchall())

    pool = []
    for pid, page in tqdm(db.execute("SELECT pid, html FROM problem ORDER BY pid").fetchall(), desc="problems"):
        if counts.get(pid, 0) < T.train_min_human:
            continue
        text = to_text(page)
        if not is_usable(page, text) or len(text) > T.max_statement_chars:
            continue
        pool.append({"task_id": pid, "kind": "py", "statement": text, "tests": _tests(db, pid, page)})
    print(f"{len(pool)} usable problems with >= {T.train_min_human} accepted users")

    # Eval: many accepted humans and at least two trustworthy tests.
    cand = [p for p in pool if counts[p["task_id"]] >= T.min_human and len(p["tests"]) >= 1]
    rng.shuffle(cand)
    cand = cand[: int(T.n_eval * T.eval_oversample)]
    for c in cand:
        c["_sols"] = _accepted_py3(db, c["task_id"], T.max_solution_chars, rng)[: T.max_human]
    cand = [c for c in cand if len(c["_sols"]) >= T.min_human]
    cand = _validate_tests(cand, cfg)
    _filter_humans(cand, cfg)
    evals = [c for c in cand if len(c["_sols"]) >= T.min_human][: T.n_eval]
    if len(evals) < T.n_eval:
        print(f"WARNING: only {len(evals)} eval tasks qualify (wanted {T.n_eval}); "
              "raise tasks.eval_oversample or lower tasks.min_human")

    out.mkdir(parents=True, exist_ok=True)
    write_jsonl(out / "eval.jsonl", ({k: v for k, v in c.items() if k != "_sols"} | {"n_human": len(c["_sols"])}
                                     for c in evals))
    write_jsonl(out / "humans.jsonl.gz", ({"task_id": c["task_id"], "solutions": c["_sols"]} for c in evals))

    # Train: disjoint problems whose statements do not near-duplicate an eval statement
    # (AtCoder reuses problems across contests under different ids).
    eval_ids = {c["task_id"] for c in evals}
    eval_sh = [_shingles(c["statement"]) for c in evals]

    def near_dup(text):
        s = _shingles(text)
        return any(len(s & e) > 0.5 * min(len(s), len(e)) for e in eval_sh)

    train_pool = [p for p in pool if p["task_id"] not in eval_ids]
    rng.shuffle(train_pool)
    train, dropped = [], 0
    for p in tqdm(train_pool, desc="train problems"):
        if len(train) >= T.n_train:
            break
        if near_dup(p["statement"]):
            dropped += 1
            continue
        sols = _accepted_py3(db, p["task_id"], T.max_solution_chars, rng)[: T.train_solutions]
        if sols:
            train.append((p, sols))
    rows = [{"task_id": p["task_id"], "messages": prompts.messages(p), "response": prompts.response(p, s["code"])}
            for p, sols in train for s in sols]
    write_jsonl(out / "sft_train.jsonl", rows)
    print(f"eval tasks: {len(evals)}  train problems: {len(train)} ({len(rows)} examples), "
          f"{dropped} near-duplicates of eval dropped")
