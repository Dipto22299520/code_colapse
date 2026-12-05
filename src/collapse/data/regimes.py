"""Plan v2 tuning data. Same problems, same number of examples; only the data changes.

build      -> tasks/sft_hwide.jsonl    k human solutions from k different approach clusters
              tasks/sft_hnarrow.jsonl  k human solutions from the single largest cluster
              tasks/train_eval.jsonl   the training problems with validated tests (suite "train"),
                                       needed to find a model's own correct samples
self_data  -> tasks/sft_<name>.jsonl   a model's own correct samples on the training problems

The training problems are the ones already in tasks/sft_train.jsonl (their prompts are reused
verbatim). H-wide and H-narrow use only problems where both picks are possible, so the two
files cover exactly the same problems.
"""
from __future__ import annotations

import random
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from tqdm import tqdm

from .. import prompts
from ..diversity.features import describe
from ..diversity.metrics import HumanSpace
from ..io import read_jsonl, write_jsonl


def pick_wide_narrow(codes: list[str], k: int, tau: float, rng: random.Random) -> tuple[list[str], list[str]] | None:
    """(wide, narrow) picks from one problem's solutions, or None when the problem has fewer
    than k clusters or its largest cluster has fewer than k solutions."""
    appr = [frozenset(describe(c)["approach"]) for c in codes]
    hs = HumanSpace(appr, tau, 0.1)
    groups = defaultdict(list)
    for c, a in zip(codes, appr):
        groups[hs.assign(a)].append(c)
    order = sorted(groups.values(), key=len, reverse=True)
    if len(order) < k or len(order[0]) < k:
        return None
    wide = [rng.choice(g) for g in order[:k]]
    narrow = rng.sample(order[0], k)
    return wide, narrow


def build(db_path: Path, out: Path, cfg, tests: bool = True) -> None:
    from .codenet import _accepted_py3, _tests, _validate_tests
    from .statement import to_text

    T, R = cfg.tasks, cfg.regimes
    rng = random.Random(R.seed)
    db = sqlite3.connect(db_path)
    msgs = {}
    for r in read_jsonl(out / "sft_train.jsonl"):
        msgs.setdefault(r["task_id"], r["messages"])
    if not msgs:
        raise SystemExit(f"no training problems in {out / 'sft_train.jsonl'}")
    wide, narrow, cands = [], [], []
    for pid in tqdm(msgs, desc="training problems"):
        sols = _accepted_py3(db, pid, T.max_solution_chars, rng)[: T.max_human]
        got = pick_wide_narrow([s["code"] for s in sols], R.per_problem, cfg.diversity.tau, rng)
        if got:
            task = {"task_id": pid, "kind": "py"}
            wide += [{"task_id": pid, "messages": msgs[pid], "response": prompts.response(task, c)} for c in got[0]]
            narrow += [{"task_id": pid, "messages": msgs[pid], "response": prompts.response(task, c)} for c in got[1]]
        if tests:
            page = db.execute("SELECT html FROM problem WHERE pid = ?", (pid,)).fetchone()
            if page and sols:
                cands.append({"task_id": pid, "kind": "py", "statement": to_text(page[0]),
                              "tests": _tests(db, pid, page[0]), "_sols": sols})
    write_jsonl(out / "sft_hwide.jsonl", wide)
    write_jsonl(out / "sft_hnarrow.jsonl", narrow)
    print(f"H-wide / H-narrow: {len(wide) // R.per_problem} of {len(msgs)} problems qualify "
          f"({len(wide)} examples each, {R.per_problem} per problem)")
    if tests:
        kept = _validate_tests([c for c in cands if c["tests"]], cfg)
        write_jsonl(out / "train_eval.jsonl", [{k: v for k, v in c.items() if k != "_sols"} for c in kept])
        print(f"train_eval: {len(kept)} of {len(msgs)} training problems have >= 2 validated tests")


def self_data(tasks: list[dict], run_dir: Path, out_file: Path, cfg, size: int | None = None,
              top_only: bool = False) -> dict:
    """SFT data from a model's own correct samples on the training problems.

    Each solved problem contributes its distinct correct programs in random order. Problems
    are visited in rounds (one more program per problem each round, cycling when a problem
    runs out) until `size` examples are written, so every regime trains on the same number
    of examples. `top_only` keeps only programs with the problem's most common correct
    approach (the fallback variant if plain self-distillation does not narrow).
    """
    R = cfg.regimes
    rng = random.Random(R.seed)
    by_id = {t["task_id"]: t for t in tasks}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(run_dir / "samples.jsonl.gz")}
    pool = {}
    for j in read_jsonl(run_dir / "judged.jsonl.gz"):
        t = by_id.get(j["task_id"])
        if not t or j["task_id"] not in samples:
            continue
        codes = [prompts.program(t, x) for x, ok in zip(samples[j["task_id"]], j["passes"]) if ok]
        codes = [c for c in codes if c]
        if top_only and codes:
            appr = [tuple(describe(c)["approach"]) for c in codes]
            top = Counter(appr).most_common(1)[0][0]
            codes = [c for c, a in zip(codes, appr) if a == top]
        distinct = list(dict.fromkeys(codes))
        if distinct:
            rng.shuffle(distinct)
            pool[j["task_id"]] = distinct
    if not pool:
        raise SystemExit(f"no correct samples in {run_dir}; run sample and judge on suite 'train' first")
    size = size or R.per_problem * len(pool)
    rows, r = [], 0
    while len(rows) < size:
        for tid, codes in pool.items():
            if len(rows) >= size:
                break
            rows.append({"task_id": tid, "messages": prompts.messages(by_id[tid]),
                         "response": prompts.response(by_id[tid], codes[r % len(codes)])})
        r += 1
    write_jsonl(out_file, rows)
    info = {"examples": len(rows), "problems_solved": len(pool), "problems": len(by_id),
            "distinct_programs": len({(x["task_id"], x["response"]) for x in rows}), "rounds": r}
    print(f"{out_file.name}: {info}")
    return info
