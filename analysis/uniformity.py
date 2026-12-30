"""How alike are the programs of code models, compared with the programs of different people?

The question behind the word "homogenization". Take one problem and draw two programs at random.
How alike are they when both come from people, from one model, or from two different models?

Two measures, both for a pair of programs (a, b) with approach sets A and B:
  alike      Jaccard similarity |A & B| / |A | B|  (1 when both sets are empty)
  identical  1 if A == B, else 0
For two sources S and T the score is the mean over all pairs (one program from S, one from T). Within
one source the pairs are two *different* programs. Both are plain averages over pairs, so they do not
depend on how many programs a source has (no rarefaction needed, and every problem can be used).

Sources, on the 358 problems of the `free` suite, all without a ban in the prompt:
  human     the accepted human solutions (100 to 300 per problem, one per person)
  models    six released instruct models: Qwen2.5-Coder 0.5B, 1.5B, 3B, 7B and DeepSeek-Coder 1.3B, 6.7B
            (256 samples per problem for the two small main models, 128 for the others)
Main analysis: every program that parses. Check: correct programs only (problems where both sources
have at least MIN_CORRECT). Two more checks change what counts as the approach: `calls` leaves out
syntax forms (loops, comprehension, slices, ...), so that only calls, modules and data structures count;
`used` leaves out bare imports (`m:`), because contest programmers paste templates that import modules
they never call (a call into a module still counts, as `f:module.name`).

Under a ban (263 problems, five models): the same scores among programs that obey the ban, against the
human solutions that do not use the feature.

Also: for every feature of a problem, the share of human solutions and of each model's programs that
use it (is a majority choice of people amplified by the models?).

Guesses written down on 30 December 2026, before the first run of this script:
  G1  two programs of one model are more alike than two programs of two people;
  G2  two programs of two different models (also of different families) are more alike than two
      programs of two people;
  G3  a model program and a human program are less alike than two human programs;
  G4  features most people use are used even more by the models, features few people use even less;
  G5  bigger models are not less uniform than smaller ones;
  G6  among programs that obey a ban, models are still more alike than people who avoid the feature.

Model-written programs are only parsed here (ast). Nothing is executed.

Usage:  python analysis/uniformity.py --root results [--procs 8]
Writes <root>/analysis/uniformity/{uniformity.json, uniformity.md, per_task.jsonl.gz, features.jsonl.gz}.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from collapse import prompts  # noqa: E402
from collapse.diversity.features import describe, violates  # noqa: E402
from collapse.io import read_jsonl, write_jsonl  # noqa: E402

HUMAN = "human"
MODELS = {  # key -> (label, family, size in billions, run without a ban, run with the ban or None)
    "qwen05": ("Qwen 0.5B", "qwen", 0.5, "free/qwen05/base", None),
    "qwen": ("Qwen 1.5B", "qwen", 1.5, "py/qwen/base", "sban/qwen/base"),
    "qwen3b": ("Qwen 3B", "qwen", 3.0, "free/qwen3b/base", "sban/qwen3b/base"),
    "qwen7b": ("Qwen 7B", "qwen", 7.0, "free/qwen7b/base", "sban/qwen7b/base"),
    "deepseek": ("DeepSeek 1.3B", "deepseek", 1.3, "py/deepseek/base", "sban/deepseek/base"),
    "deepseek7b": ("DeepSeek 6.7B", "deepseek", 6.7, "free/deepseek7b/base", "sban/deepseek7b/base"),
}
LABEL = {HUMAN: "People"} | {k: v[0] for k, v in MODELS.items()}
MIN_CORRECT = 5
SIZE_PAIRS = [("qwen05", "qwen"), ("qwen", "qwen3b"), ("qwen3b", "qwen7b"), ("qwen", "qwen7b"), ("deepseek", "deepseek7b")]
REPS, SEED = 4000, 0
# Constructs that are a choice of approach, not of syntax. Every other `c:` feature is a syntax form.
SEMANTIC_C = {"c:sort", "c:dict", "c:set", "c:maxmin", "c:recursion", "c:bitwise"}
BINS = [0.0, 1e-9, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0 + 1e-9]


# --------------------------------------------------------------------------- pair scores

def pair_scores(sets: list[frozenset], groups: dict[str, np.ndarray], keep=None) -> dict:
    """Mean similarity of pairs of programs, for every pair of groups.

    sets    the distinct approach sets of one problem
    groups  name -> how many programs of that group have each set (same order as `sets`)
    keep    optional function: only features with keep(f) count (sets that become equal are equal)
    Returns {"n": {group: programs}, "alike": {(g, h): score}, "identical": {...}}; a score is None
    when a pair cannot be drawn (an empty group, or one program within a group).
    """
    if keep is not None:
        sets = [frozenset(f for f in s if keep(f)) for s in sets]
    vocab = sorted(set().union(*sets)) if sets else []
    col = {f: i for i, f in enumerate(vocab)}
    U = np.zeros((len(sets), max(len(vocab), 1)), np.float32)
    for i, s in enumerate(sets):
        for f in s:
            U[i, col[f]] = 1
    inter = U @ U.T
    size = U.sum(1)
    union = size[:, None] + size[None, :] - inter
    J = np.where(union > 0, inter / np.maximum(union, 1), 1.0)
    # identical: same set after `keep` (rows of U are equal)
    E = ((inter == size[:, None]) & (inter == size[None, :])).astype(np.float64)
    names = list(groups)
    W = np.stack([groups[g] for g in names]).astype(np.float64) if names else np.zeros((0, len(sets)))
    n = W.sum(1)
    out = {"n": {g: int(n[i]) for i, g in enumerate(names)}, "alike": {}, "identical": {}}
    for key, M in (("alike", J.astype(np.float64)), ("identical", E)):
        G = W @ M @ W.T
        for i, g in enumerate(names):
            for j in range(i, len(names)):
                h = names[j]
                if i == j:
                    v = (G[i, i] - n[i]) / (n[i] * (n[i] - 1)) if n[i] >= 2 else None
                else:
                    v = G[i, j] / (n[i] * n[j]) if n[i] and n[j] else None
                out[key][(g, h)] = None if v is None else float(v)
    return out


def calls_only(f: str) -> bool:
    return not f.startswith("c:") or f in SEMANTIC_C


def used_only(f: str) -> bool:
    return not f.startswith("m:")


VARIANTS = (("all", None), ("calls", calls_only), ("used", used_only))


# --------------------------------------------------------------------------- one problem

def _approach(code):
    """Approach set of a program, or None when there is no program or it does not parse."""
    if not code:
        return None
    d = describe(code)
    if d["ast_hash"].startswith("unparsable:"):
        return None
    return frozenset(d["approach"])


def _task(item):
    task, human_codes, free, ban = item
    feature = (task.get("ban") or {}).get("feature")
    index: dict[frozenset, int] = {}
    members: dict[str, list[int]] = {}

    def add(group, approaches):
        members[group] = [index.setdefault(a, len(index)) for a in approaches]

    H = [a for a in map(_approach, human_codes) if a is not None]
    add(HUMAN, H)
    info = {"task_id": task["task_id"], "n_human": len(human_codes), "valid": {}, "correct": {}}
    shares = {}
    for m, (texts, passes) in free.items():
        A = [_approach(prompts.program(task, t)) for t in texts]
        ok = [a for a in A if a is not None]
        add(m, ok)
        add("ok:" + m, [a for a, p in zip(A, passes) if a is not None and p])
        add("bad:" + m, [a for a, p in zip(A, passes) if a is not None and not p])
        info["valid"][m] = len(ok) / len(A)
        info["correct"][m] = sum(map(bool, passes)) / len(A)
        shares[m] = ok
        if feature:
            add("freeavoid:" + m, [a for a in ok if not violates(set(a), feature)])
    if feature:
        add("avoid:" + HUMAN, [a for a in H if not violates(set(a), feature)])
        info["use"] = {HUMAN: float(np.mean([violates(set(a), feature) for a in H]))}
        info["use_ban"], info["valid_ban"] = {}, {}
        for m, ok in shares.items():
            info["use"][m] = float(np.mean([violates(set(a), feature) for a in ok])) if ok else None
        for m, (texts, passes) in ban.items():
            A = [_approach(prompts.program(task, t)) for t in texts]
            ok = [(a, p) for a, p in zip(A, passes) if a is not None]
            add("ban:" + m, [a for a, _ in ok])
            add("obey:" + m, [a for a, _ in ok if not violates(set(a), feature)])
            add("obeyok:" + m, [a for a, p in ok if p and not violates(set(a), feature)])
            info["valid_ban"][m] = len(ok) / len(A)
            info["use_ban"][m] = float(np.mean([violates(set(a), feature) for a, _ in ok])) if ok else None
    sets = sorted(index, key=index.get)
    groups = {g: np.bincount(ix, minlength=len(sets)) if ix else np.zeros(len(sets), int) for g, ix in members.items()}
    for name, keep in VARIANTS:
        s = pair_scores(sets, groups, keep)
        info[name] = {k: {f"{a}|{b}": v for (a, b), v in s[k].items()} for k in ("alike", "identical")}
        info["n"] = s["n"]
    # share of every feature among people and among each model's programs
    feats = sorted(set().union(*sets)) if sets else []
    srcs = [HUMAN] + list(free)
    tot = {g: max(groups[g].sum(), 1) for g in srcs}
    rows = []
    for f in feats:
        has = np.array([f in s for s in sets], float)
        rows.append({"task_id": task["task_id"], "feature": f, "banned": f == feature}
                    | {g: float(groups[g] @ has / tot[g]) for g in srcs}
                    | {"ok:" + m: (float(groups["ok:" + m] @ has / groups["ok:" + m].sum())
                                   if groups["ok:" + m].sum() >= MIN_CORRECT else None) for m in free})
    return info, rows


# --------------------------------------------------------------------------- loading

def _run(root: Path, run: str):
    d = root / "runs" / run
    texts = {r["task_id"]: r["texts"] for r in read_jsonl(d / "samples.jsonl.gz")}
    passes = {r["task_id"]: r["passes"] for r in read_jsonl(d / "judged.jsonl.gz")}
    return texts, passes


def load(root: Path, limit: int | None = None):
    tasks = list(read_jsonl(root / "tasks" / "free.jsonl"))[:limit]
    ban = {t["task_id"]: t["ban"] for t in read_jsonl(root / "tasks" / "sban.jsonl")}
    ids = {t["task_id"] for t in tasks}
    humans = {r["task_id"]: [s["code"] for s in r["solutions"]] for r in read_jsonl(root / "tasks" / "humans.jsonl.gz")
              if r["task_id"] in ids}
    free = {m: _run(root, v[3]) for m, v in MODELS.items()}
    banr = {m: _run(root, v[4]) for m, v in MODELS.items() if v[4]}
    items = []
    for t in tasks:
        i = t["task_id"]
        t = {k: v for k, v in t.items() if k not in ("statement", "tests")} | ({"ban": ban[i]} if i in ban else {})
        f = {m: (tx[i], ps[i]) for m, (tx, ps) in free.items()}
        b = {m: (tx[i], ps[i]) for m, (tx, ps) in banr.items()} if i in ban else {}
        for m, (tx, ps) in (f | {"ban:" + m: v for m, v in b.items()}).items():
            assert len(tx) == len(ps), (i, m)
        items.append((t, humans[i], f, b))
    return items


# --------------------------------------------------------------------------- statistics

class Table:
    """Per-problem scores with paired bootstrap intervals over problems."""

    def __init__(self, infos: list[dict], variant: str, measure: str):
        self.infos, self.v, self.k = infos, variant, measure
        self.rng_idx = None

    def col(self, a: str, b: str) -> np.ndarray:
        out = []
        for r in self.infos:
            d = r[self.v][self.k]
            x = d.get(f"{a}|{b}", d.get(f"{b}|{a}", None)) if (f"{a}|{b}" in d or f"{b}|{a}" in d) else None
            out.append(np.nan if x is None else x)
        return np.array(out, float)

    def n(self, g: str) -> np.ndarray:
        return np.array([r["n"].get(g, 0) for r in self.infos], float)


def boot(x: np.ndarray, reps: int = REPS, seed: int = SEED) -> dict:
    """Mean with a 95% interval; problems with a missing value are left out."""
    x = x[~np.isnan(x)]
    if not len(x):
        return {"est": None, "lo": None, "hi": None, "n": 0}
    rng = np.random.default_rng(seed)
    b = x[rng.integers(0, len(x), (reps, len(x)))].mean(1)
    return {"est": float(x.mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)), "n": int(len(x))}


def fmt(d: dict, signed: bool = False) -> str:
    if d["est"] is None:
        return "n/a"
    s = "+" if signed else ""
    return f"{d['est']:{s}.3f} [{d['lo']:{s}.3f}, {d['hi']:{s}.3f}]"


def summarise(infos: list[dict], rows: list[dict]) -> dict:
    ms = list(MODELS)
    fam = {m: MODELS[m][1] for m in ms}
    cross_fam = [(a, b) for i, a in enumerate(ms) for b in ms[i + 1:] if fam[a] != fam[b]]
    same_fam = [(a, b) for i, a in enumerate(ms) for b in ms[i + 1:] if fam[a] == fam[b]]
    out: dict = {"n_tasks": len(infos), "models": {m: {"label": v[0], "family": v[1], "size": v[2]} for m, v in MODELS.items()}}
    out["valid"] = {m: float(np.mean([r["valid"][m] for r in infos])) for m in ms}
    out["correct"] = {m: float(np.mean([r["correct"][m] for r in infos])) for m in ms}
    for variant, _ in VARIANTS:
        for measure in ("alike", "identical"):
            T = Table(infos, variant, measure)
            hh = T.col(HUMAN, HUMAN)
            o: dict = {"within": {HUMAN: boot(hh)}, "within_minus_people": {}, "with_people": {}, "with_people_minus_people": {},
                       "cross": {}, "matrix": {}}
            for m in ms:
                o["within"][m] = boot(T.col(m, m))
                o["within_minus_people"][m] = boot(T.col(m, m) - hh)
                o["with_people"][m] = boot(T.col(m, HUMAN))
                o["with_people_minus_people"][m] = boot(T.col(m, HUMAN) - hh)
            for a in [HUMAN] + ms:
                for b in [HUMAN] + ms:
                    o["matrix"][f"{a}|{b}"] = float(np.nanmean(T.col(a, b)))
            for name, pairs in (("two_models_other_family", cross_fam), ("two_models_same_family", same_fam),
                                ("two_models_any", cross_fam + same_fam)):
                x = np.nanmean(np.stack([T.col(a, b) for a, b in pairs]), 0)
                o["cross"][name] = boot(x)
                o["cross"][name + "_minus_people"] = boot(x - hh)
            x = np.nanmean(np.stack([T.col(m, HUMAN) for m in ms]), 0)
            o["cross"]["model_and_person"] = boot(x)
            o["cross"]["model_and_person_minus_people"] = boot(x - hh)
            # a pool of the six models, each used equally: two programs from the pool
            pool = np.nanmean(np.stack([T.col(a, b) for a in ms for b in ms]), 0)
            o["cross"]["model_pool"] = boot(pool)
            o["cross"]["model_pool_minus_people"] = boot(pool - hh)
            # correct programs only
            c: dict = {"within": {}, "within_minus_people": {}, "cross": {}, "wrong": {}, "wrong_minus_people": {},
                       "with_people": {}, "with_people_minus_people": {}, "common": {}}
            okw = {}
            for m in ms:
                keep = T.n("ok:" + m) >= MIN_CORRECT
                okw[m] = x = np.where(keep, T.col("ok:" + m, "ok:" + m), np.nan)
                c["within"][m] = boot(x)
                c["within_minus_people"][m] = boot(x - hh)
                y = np.where(keep, T.col("ok:" + m, HUMAN), np.nan)
                c["with_people"][m] = boot(y)
                c["with_people_minus_people"][m] = boot(y - hh)
                w = np.where(T.n("bad:" + m) >= MIN_CORRECT, T.col("bad:" + m, "bad:" + m), np.nan)
                c["wrong"][m] = boot(w)
                c["wrong_minus_people"][m] = boot(w - hh)
            # the same problems for every model: all six, and the five without the smallest
            for name, group in (("six", ms), ("five", [m for m in ms if m != "qwen05"])):
                sel = ~np.isnan(np.stack([okw[m] for m in group])).any(0)
                c["common"][name] = {"n": int(sel.sum()), "people": boot(np.where(sel, hh, np.nan))} | {
                    m: boot(np.where(sel, okw[m], np.nan)) for m in group} | {
                    m + "_minus_people": boot(np.where(sel, okw[m] - hh, np.nan)) for m in group}
            xs = []
            for a, b in cross_fam:
                keep = (T.n("ok:" + a) >= MIN_CORRECT) & (T.n("ok:" + b) >= MIN_CORRECT)
                xs.append(np.where(keep, T.col("ok:" + a, "ok:" + b), np.nan))
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                x = np.nanmean(np.stack(xs), 0)
            c["cross"]["two_models_other_family"] = boot(x)
            c["cross"]["two_models_other_family_minus_people"] = boot(x - hh)
            o["correct_only"] = c
            # bigger against smaller model of the same family, paired by problem
            o["size"] = {}
            for small, big in SIZE_PAIRS:
                both = ~np.isnan(okw[small]) & ~np.isnan(okw[big])
                o["size"][f"{small}|{big}"] = {"all": boot(T.col(big, big) - T.col(small, small)),
                                               "correct": boot(np.where(both, okw[big] - okw[small], np.nan))}
            # under a ban
            banned = np.array(["use" in r for r in infos])
            ha = T.col("avoid:" + HUMAN, "avoid:" + HUMAN)
            b_: dict = {"people_avoiding": boot(np.where(banned, ha, np.nan)), "obey_within": {}, "obey_within_minus_people": {},
                        "free_within": {}, "ban_within": {}}
            bm = [m for m in ms if MODELS[m][4]]
            for m in bm:
                x = T.col("obey:" + m, "obey:" + m)
                b_["obey_within"][m] = boot(x)
                b_["obey_within_minus_people"][m] = boot(x - ha)
                b_["free_within"][m] = boot(np.where(banned, T.col(m, m), np.nan))
                b_["ban_within"][m] = boot(T.col("ban:" + m, "ban:" + m))
                b_.setdefault("ban_minus_free", {})[m] = boot(T.col("ban:" + m, "ban:" + m) - T.col(m, m))
                k5 = T.n("obeyok:" + m) >= MIN_CORRECT
                z = np.where(k5, T.col("obeyok:" + m, "obeyok:" + m), np.nan)
                b_.setdefault("obeyok_within", {})[m] = boot(z)
                b_.setdefault("obeyok_within_minus_people", {})[m] = boot(z - ha)
            bx = [(a, b) for a, b in cross_fam if a in bm and b in bm]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                x = np.nanmean(np.stack([T.col("obey:" + a, "obey:" + b) for a, b in bx]), 0)
            b_["two_models_other_family"] = boot(x)
            b_["two_models_other_family_minus_people"] = boot(x - ha)
            zs = [np.where((T.n("obeyok:" + a) >= MIN_CORRECT) & (T.n("obeyok:" + b) >= MIN_CORRECT),
                           T.col("obeyok:" + a, "obeyok:" + b), np.nan) for a, b in bx]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                z = np.nanmean(np.stack(zs), 0)
            b_["obeyok_two_models_other_family"] = boot(z)
            b_["obeyok_two_models_other_family_minus_people"] = boot(z - ha)
            o["ban"] = b_
            out[f"{variant}.{measure}"] = o
    # features: share among people against share among a model's programs
    H = np.array([r[HUMAN] for r in rows])
    which = np.digitize(H, BINS) - 1
    curve = []
    for k in range(len(BINS) - 1):
        sel = which == k
        if not sel.any():
            continue
        curve.append({"lo": BINS[k], "hi": min(BINS[k + 1], 1.0), "n": int(sel.sum()), "people": float(H[sel].mean())}
                     | {m: float(np.mean([r[m] for r, s in zip(rows, sel) if s])) for m in ms})
    out["feature_curve"] = curve
    curve_ok = []
    for k in range(len(BINS) - 1):
        sel = which == k
        row = {"lo": BINS[k], "hi": min(BINS[k + 1], 1.0)}
        for m in ms:
            v = [(r[HUMAN], r["ok:" + m]) for r, s in zip(rows, sel) if s and r["ok:" + m] is not None]
            row[m] = {"n": len(v), "people": float(np.mean([a for a, _ in v])) if v else None,
                      "model": float(np.mean([b for _, b in v])) if v else None}
        curve_ok.append(row)
    out["feature_curve_correct"] = curve_ok
    # decided features: used by nearly all or nearly none of a source's programs
    contested = (H >= 0.2) & (H <= 0.8)
    task_of = np.array([r["task_id"] for r in rows])
    ids = [r["task_id"] for r in infos]

    def per_task(v):
        return np.array([v[(task_of == i) & contested].mean() if ((task_of == i) & contested).any() else np.nan for i in ids])

    dec = {HUMAN: per_task(np.abs(H - 0.5) * 2)}
    out["contested"] = {"n_pairs": int(contested.sum()), "decided": {HUMAN: boot(dec[HUMAN])}, "decided_minus_people": {},
                        "extreme_share": {}}
    for m in ms:
        M = np.array([r[m] for r in rows])
        dec[m] = per_task(np.abs(M - 0.5) * 2)
        out["contested"]["decided"][m] = boot(dec[m])
        out["contested"]["decided_minus_people"][m] = boot(dec[m] - dec[HUMAN])
        out["contested"]["extreme_share"][m] = float((((M < 0.1) | (M > 0.9)) & contested).sum() / contested.sum())
    # banned feature
    bi = [r for r in infos if "use" in r]
    out["banned_feature"] = {"n_tasks": len(bi), "use": {g: boot(np.array([np.nan if r["use"].get(g) is None else r["use"][g] for r in bi]))
                                                           for g in [HUMAN] + ms},
                             "use_ban": {m: boot(np.array([np.nan if r["use_ban"].get(m) is None else r["use_ban"][m] for r in bi]))
                                         for m in ms if MODELS[m][4]}}
    return out


# --------------------------------------------------------------------------- report

def report(S: dict) -> str:
    ms = list(MODELS)
    L = ["# How alike are the programs of code models and of people?", "",
         f"{S['n_tasks']} problems, no ban in the prompt. Every program that parses is used. Scores are means over pairs of "
         "programs, then over problems; intervals are 95% bootstrap intervals over problems. Model-written programs are "
         "parsed only.", ""]
    for variant, title in (("all", "Whole approach (the measure used everywhere else in the project)"),
                           ("calls", "Check: calls, modules and data structures only (syntax forms left out)"),
                           ("used", "Check: bare imports left out (a module counts only when it is called)")):
        L += [f"## {title}", ""]
        for measure, what in (("alike", "How alike two programs are (Jaccard similarity of the approach sets)"),
                              ("identical", "Chance that two programs have exactly the same approach")):
            o = S[f"{variant}.{measure}"]
            L += [f"### {what}", "",
                  "| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |",
                  "|---|---|---|---|---|---|",
                  f"| People | | {fmt(o['within'][HUMAN])} | | | |"]
            for m in ms:
                L.append(f"| {LABEL[m]} | {S['valid'][m]:.1%} | {fmt(o['within'][m])} | {fmt(o['within_minus_people'][m], True)} | "
                         f"{fmt(o['with_people'][m])} | {fmt(o['with_people_minus_people'][m], True)} |")
            c = o["cross"]
            L += ["", "| Pair | Score | minus two people |", "|---|---|---|",
                  f"| Two people | {fmt(o['within'][HUMAN])} | |"]
            for key, name in (("two_models_other_family", "Two models of different families (8 pairs)"),
                              ("two_models_same_family", "Two models of the same family (7 pairs)"),
                              ("two_models_any", "Two different models (15 pairs)"),
                              ("model_pool", "Two programs from a pool of the six models"),
                              ("model_and_person", "A model and a person")):
                L.append(f"| {name} | {fmt(c[key])} | {fmt(c[key + '_minus_people'], True)} |")
            L += ["", "All pairs of sources (mean over problems):", "", "| | " + " | ".join(LABEL[g] for g in [HUMAN] + ms) + " |",
                  "|---|" + "---|" * (len(ms) + 1)]
            for a in [HUMAN] + ms:
                L.append(f"| {LABEL[a]} | " + " | ".join(f"{o['matrix'][f'{a}|{b}']:.3f}" for b in [HUMAN] + ms) + " |")
            k = o["correct_only"]
            L += ["", f"Correct programs only (problems where the source has at least {MIN_CORRECT} correct programs; people on the same problems):", "",
                  "| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | "
                  "Two of its wrong programs | minus two people |", "|---|---|---|---|---|---|---|---|"]
            for m in ms:
                L.append(f"| {LABEL[m]} | {k['within'][m]['n']} | {fmt(k['within'][m])} | {fmt(k['within_minus_people'][m], True)} | "
                         f"{fmt(k['with_people'][m])} | {fmt(k['with_people_minus_people'][m], True)} | "
                         f"{fmt(k['wrong'][m])} | {fmt(k['wrong_minus_people'][m], True)} |")
            x = k["cross"]
            L += [f"| Two models of different families | {x['two_models_other_family']['n']} | {fmt(x['two_models_other_family'])} | "
                  f"{fmt(x['two_models_other_family_minus_people'], True)} | | | | |", ""]
            for name, group in (("six", ms), ("five", [m for m in ms if m != "qwen05"])):
                cm = k["common"][name]
                L += [f"Correct programs, the same {cm['n']} problems for all {name} models: people {fmt(cm['people'])}; "
                      + "; ".join(f"{LABEL[m]} {fmt(cm[m])} ({fmt(cm[m + '_minus_people'], True)})" for m in group) + ".", ""]
            L += ["Bigger minus smaller model of the same family, paired by problem: "
                  + "; ".join(f"{LABEL[q.split('|')[1]]} minus {LABEL[q.split('|')[0]]}: all programs {fmt(v['all'], True)}, correct programs "
                              f"{fmt(v['correct'], True)} ({v['correct']['n']} problems)" for q, v in o["size"].items()) + ".", ""]
            b = o["ban"]
            L += ["Under a ban (programs that obey it, against the people who do not use the feature):", "",
                  "| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |",
                  "|---|---|---|---|---|---|",
                  f"| People who avoid the feature | {b['people_avoiding']['n']} | | | {fmt(b['people_avoiding'])} | |"]
            for m in b["obey_within"]:
                L.append(f"| {LABEL[m]} | {b['obey_within'][m]['n']} | {fmt(b['free_within'][m])} | {fmt(b['ban_within'][m])} | "
                         f"{fmt(b['obey_within'][m])} | {fmt(b['obey_within_minus_people'][m], True)} |")
            L += [f"| Two models of different families | {b['two_models_other_family']['n']} | | | {fmt(b['two_models_other_family'])} | "
                  f"{fmt(b['two_models_other_family_minus_people'], True)} |", "",
                  "Change of \"two of its own programs\" from no ban to the ban (all programs): "
                  + "; ".join(f"{LABEL[m]} {fmt(v, True)}" for m, v in b["ban_minus_free"].items()) + ".", "",
                  f"Programs that obey the ban and are correct (at least {MIN_CORRECT}), minus people who avoid the feature: "
                  + "; ".join(f"{LABEL[m]} {fmt(b['obeyok_within'][m])} ({fmt(v, True)}, {v['n']} problems)"
                              for m, v in b["obeyok_within_minus_people"].items())
                  + f"; two models of different families {fmt(b['obeyok_two_models_other_family'])} "
                    f"({fmt(b['obeyok_two_models_other_family_minus_people'], True)}, {b['obeyok_two_models_other_family']['n']} problems).", ""]
    L += ["## Is a majority choice of people amplified?", "",
          "Every (problem, feature) pair, grouped by the share of human solutions that use the feature. Cells: mean share of "
          "the source's programs that use it.", "",
          "| Share among people | Pairs | People | " + " | ".join(LABEL[m] for m in ms) + " |", "|---|---|---|" + "---|" * len(ms)]
    for r in S["feature_curve"]:
        name = "0 (no person uses it)" if r["hi"] <= 1e-9 else f"{max(r['lo'], 0):.1f} to {r['hi']:.1f}"
        L.append(f"| {name} | {r['n']} | {r['people']:.3f} | " + " | ".join(f"{r[m]:.3f}" for m in ms) + " |")
    L += ["", f"The same for correct programs only (problems with at least {MIN_CORRECT}); each cell is people -> model on the model's own problems.", "",
          "| Share among people | " + " | ".join(LABEL[m] for m in ms) + " |", "|---|" + "---|" * len(ms)]
    for r in S["feature_curve_correct"]:
        name = "0 (no person uses it)" if r["hi"] <= 1e-9 else f"{max(r['lo'], 0):.1f} to {r['hi']:.1f}"
        L.append(f"| {name} | " + " | ".join("n/a" if not r[m]["n"] else f"{r[m]['people']:.3f} -> {r[m]['model']:.3f}" for m in ms) + " |")
    c = S["contested"]
    L += ["", f"Features that 20% to 80% of the people use ({c['n_pairs']} problem-feature pairs). \"Decided\" is "
          "|share - 0.5| x 2: 0 when half the programs use the feature, 1 when all or none do.", "",
          "| Source | Decided | minus people | Share of these features used by under 10% or over 90% of its programs |", "|---|---|---|---|",
          f"| People | {fmt(c['decided'][HUMAN])} | | 0 by definition |"]
    for m in ms:
        L.append(f"| {LABEL[m]} | {fmt(c['decided'][m])} | {fmt(c['decided_minus_people'][m], True)} | {c['extreme_share'][m]:.1%} |")
    b = S["banned_feature"]
    L += ["", f"## The banned feature ({b['n_tasks']} problems)", "",
          "| Source | Uses it, no ban | Uses it, with the ban |", "|---|---|---|", f"| People | {fmt(b['use'][HUMAN])} | |"]
    for m in ms:
        L.append(f"| {LABEL[m]} | {fmt(b['use'][m])} | {fmt(b['use_ban'][m]) if m in b['use_ban'] else ''} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results")
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--summary-only", action="store_true", help="reuse per_task.jsonl.gz and features.jsonl.gz")
    a = ap.parse_args()
    root = Path(a.root)
    out = root / "analysis" / "uniformity"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if a.summary_only:
        infos, rows = list(read_jsonl(out / "per_task.jsonl.gz")), list(read_jsonl(out / "features.jsonl.gz"))
    else:
        items = load(root, a.limit)
        print(f"{len(items)} problems loaded in {time.time() - t0:.0f} s", flush=True)
        with mp.Pool(a.procs) as pool:
            res = pool.map(_task, items, chunksize=2)
        infos = [r[0] for r in res]
        rows = [x for r in res for x in r[1]]
        write_jsonl(out / "per_task.jsonl.gz", infos)
        write_jsonl(out / "features.jsonl.gz", rows)
    S = summarise(infos, rows)
    (out / "uniformity.json").write_text(json.dumps(S, indent=1))
    (out / "uniformity.md").write_text(report(S))
    print(f"done in {time.time() - t0:.0f} s -> {out}")


if __name__ == "__main__":
    main()
