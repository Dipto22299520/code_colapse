"""Plan v2, piece 3: does a model's diversity on a task predict success under a ban?

Unit: one (model condition, task) pair, for every condition with runs/py and the ban suites.

  success under the ban ~ diversity + unconstrained pass rate + greedy confidence + family
                          + (1 | task) + (1 | condition) + (1 | observation)

Binomial (64 samples per pair), logit link, fitted by the Laplace approximation. Predictors are
z-scored, so a coefficient is the change in log-odds per SD. The pass rate enters as a logit.
The observation term absorbs overdispersion; the condition term keeps differences between a
handful of models from being counted once per task. Family has two levels: a fixed effect.

Diversity: distinct_approach (main) among m correct programs drawn from half A of the 256
unconstrained samples (even indices), so a pair needs >= m correct programs there. m = 10 is the
main setting, m = 20 the check. Outcomes:
  prompted   success with the ban in the prompt (fresh samples)
  filtered   correct programs of half B (odd indices) that avoid the feature, out of 128;
             the pass rate control then comes from half A
Is it specific to bans? The ban suite and the self-evident control (ctl-self) are stacked; the
ban:diversity interaction is the effect of diversity beyond the one it has under a harmless
constraint. Does it separate models? Diversity is split into the task's mean over conditions
(between tasks) and the condition's deviation from it (within task).

  python analysis/ban_regression.py --root <COLLAPSE_ROOT> [--procs 12] [--selftest]
Needs scipy. Read-only on tasks/ and runs/; writes <root>/analysis/ban_regression/.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import multiprocessing as mp
import time
from pathlib import Path

import numpy as np
from scipy import optimize, sparse
from scipy.sparse.linalg import splu

SUITES = ("sban", "sban-syn", "ctl-self", "ctl-neutral", "ctl-prefix")
MEASURES = ("distinct_approach", "approach_entropy", "mass_coverage", "rare_recall", "distinct_ast")
MAIN = "distinct_approach"
MS = (10, 20)


# ------------------------------------------------------------------ table

def _task_rows(item):
    """All conditions of one task: split-half diversity and filtered counts."""
    from collapse.diversity.features import describe, violates
    from collapse.diversity.metrics import HumanSpace, task_diversity
    from collapse.prompts import extract_code

    tid, codes, runs, bans, D = item
    hs = HumanSpace([frozenset(describe(c)["approach"]) for c in codes], D["tau"], D["rare"])
    out = []
    for cond, (texts, passes, conf, sty) in runs.items():
        prog = {i: describe(extract_code(texts[i]) or "") for i, ok in enumerate(passes) if ok}
        A = [prog[i] for i in sorted(prog) if i % 2 == 0]
        B = [prog[i] for i in sorted(prog) if i % 2 == 1]
        n = len(passes)
        row = {"task": tid, "cond": cond, "n": n, "c": len(prog), "nA": (n + 1) // 2, "cA": len(A),
               "nB": n // 2, "cB": len(B), "conf": conf}
        for m in MS:
            d = task_diversity(A, hs, m, D["reps"], D["kl_alpha"], D["seed"])
            for k in MEASURES:
                row[f"{k}@{m}"] = d[k] if d else None
        for s, f in bans.items():
            row[f"avoidB:{s}"] = sum(not violates(set(p["approach"]), f) for p in B)
            row[f"avoidA:{s}"] = sum(not violates(set(p["approach"]), f) for p in A)
        out.append(row)
    return out


def build(root: Path, procs: int) -> list[dict]:
    from collapse.config import load
    from collapse.io import read_jsonl

    cfg = load()
    D = {k: cfg.diversity[k] for k in ("tau", "rare", "reps", "kl_alpha", "seed")}
    j1 = list(cfg.score.temperatures).index(1.0)
    conds = sorted(f"{p.parts[-3]}/{p.parts[-2]}" for p in (root / "runs/py").glob("*/*/metrics.json")
                   if all((root / "runs" / s / p.parts[-3] / p.parts[-2] / "metrics.json").exists() for s in SUITES))
    bans = {}
    for s in ("sban", "sban-syn"):
        for t in read_jsonl(root / "tasks" / f"{s}.jsonl"):
            bans.setdefault(t["task_id"], {})[s] = t["ban"]["feature"]
    per_task: dict = {t: {} for t in bans}
    for c in conds:
        d = root / "runs/py" / c
        J = {r["task_id"]: r["passes"] for r in read_jsonl(d / "judged.jsonl.gz")}
        P = {r["task_id"]: r for r in read_jsonl(d / "per_task.jsonl.gz")}
        for r in read_jsonl(d / "samples.jsonl.gz"):
            t = r["task_id"]
            if t in per_task:
                conf = P[t].get("conf_tok")
                per_task[t][c] = (r["texts"], J[t], conf[j1] if conf else None, None)
    items = [(r["task_id"], [s["code"] for s in r["solutions"]], per_task[r["task_id"]], bans[r["task_id"]], D)
             for r in read_jsonl(root / "tasks/humans.jsonl.gz") if r["task_id"] in per_task]
    with mp.get_context("fork").Pool(procs) as pool:
        rows = [x for xs in pool.imap_unordered(_task_rows, items, chunksize=2) for x in xs]
    S = {(s, c): {r["task_id"]: r for r in read_jsonl(root / "runs" / s / c / "per_task.jsonl.gz")}
         for s in SUITES for c in conds}
    for r in rows:
        for s in SUITES:
            b = S[s, r["cond"]].get(r["task"])
            if b:
                r[f"n:{s}"], r[f"ok:{s}"] = b["n"], round(b["success"] * b["n"])
    return sorted(rows, key=lambda r: (r["cond"], r["task"]))


# ------------------------------------------------------------------ model

def fit(X, y, n, groups, names):
    """Binomial GLMM, logit link, Laplace approximation (coefficients integrated with a flat
    prior, i.e. REML-like). groups: {name: integer codes}; an observation effect is added."""
    N = len(y)
    X = np.asarray(X, float)
    Z = [sparse.csr_matrix((np.ones(N), (np.arange(N), g)), shape=(N, g.max() + 1)) for g in groups.values()]
    Z.append(sparse.identity(N, format="csr"))
    q = [z.shape[1] for z in Z]
    M = sparse.hstack([sparse.csr_matrix(X)] + Z, format="csc")
    p = X.shape[1]
    state = {"t": np.zeros(M.shape[1])}
    state["t"][0] = math.log((y.sum() + 1) / (n.sum() - y.sum() + 1))

    def mode(logsd):
        prec = np.concatenate([np.full(p, 1e-8)] + [np.full(k, math.exp(-2 * s)) for k, s in zip(q, logsd)])
        t = state["t"].copy()

        def obj(t):
            eta = M @ t
            return float(np.sum(n * np.logaddexp(0, eta) - y * eta) + 0.5 * np.sum(prec * t * t))
        f = obj(t)
        for _ in range(100):
            eta = M @ t
            mu = 1 / (1 + np.exp(-eta))
            g = M.T @ (n * mu - y) + prec * t
            H = (M.T @ M.multiply((n * mu * (1 - mu))[:, None]) + sparse.diags(prec)).tocsc()
            lu = splu(H)
            step, a = lu.solve(g), 1.0
            while obj(t - a * step) > f + 1e-10 and a > 1e-6:
                a /= 2
            t = t - a * step
            new = obj(t)
            if abs(f - new) < 1e-8:
                break
            f = new
        eta = M @ t
        mu = 1 / (1 + np.exp(-eta))
        H = (M.T @ M.multiply((n * mu * (1 - mu))[:, None]) + sparse.diags(prec)).tocsc()
        lu = splu(H)
        logdet = float(np.sum(np.log(np.abs(lu.U.diagonal()))))
        state["t"] = t
        return obj(t) + sum(k * s for k, s in zip(q, logsd)) + 0.5 * logdet, t, lu

    r = optimize.minimize(lambda s: mode(np.clip(s, -5, 3))[0], np.zeros(len(q)) - 0.3, method="Nelder-Mead",
                          options={"xatol": 0.02, "fatol": 0.01, "maxiter": 250})
    s = np.clip(r.x, -5, 3)
    _, t, lu = mode(s)
    E = np.zeros((M.shape[1], p))
    E[:p, :p] = np.eye(p)
    V = lu.solve(E)[:p]
    out = {"n_obs": N, "sd": dict(zip(list(groups) + ["observation"], np.exp(s).round(3).tolist())), "coef": {}}
    for i, k in enumerate(names):
        b, se = float(t[i]), float(math.sqrt(V[i, i]))
        out["coef"][k] = {"b": b, "se": se, "lo": b - 1.96 * se, "hi": b + 1.96 * se,
                          "p": math.erfc(abs(b / se) / math.sqrt(2))}
    return out


def z(x):
    x = np.asarray(x, float)
    return (x - x.mean()) / x.std()


def logit(c, n):
    c, n = np.asarray(c, float), np.asarray(n, float)
    return np.log((c + 0.5) / (n - c + 0.5))


def codes(xs):
    return np.unique(np.asarray(xs), return_inverse=True)[1]


def usable(T, key, *need):
    return [r for r in T if all(r.get(k) is not None for k in (key, "conf") + need)]


def fam(R):
    return np.array([float(r["cond"].startswith("deepseek")) for r in R])


def main_model(T, suite, key=f"{MAIN}@10", outcome="prompted", split=False):
    need = (f"ok:{suite}",) if outcome == "prompted" else (f"avoidB:{suite}",)
    R = usable(T, key, *need)
    d = np.array([r[key] for r in R], float)
    if outcome == "prompted":
        y, n = [r[f"ok:{suite}"] for r in R], [r[f"n:{suite}"] for r in R]
        ps = logit([r["c"] for r in R], [r["n"] for r in R])
    else:
        y, n = [r[f"avoidB:{suite}"] for r in R], [r["nB"] for r in R]
        ps = logit([r["cA"] for r in R], [r["nA"] for r in R])
    task = codes([r["task"] for r in R])
    if split:   # between-task mean and within-task deviation, both per SD of raw diversity
        mean = np.bincount(task, d) / np.bincount(task)
        dc, dn = [(mean[task] - d.mean()) / d.std(), (d - mean[task]) / d.std()], ["diversity between tasks", "diversity within task"]
    else:
        dc, dn = [z(d)], ["diversity"]
    X = np.column_stack([np.ones(len(R))] + dc + [z(ps), z([r["conf"] for r in R]), fam(R)])
    res = fit(X, np.array(y, float), np.array(n, float),
              {"task": task, "condition": codes([r["cond"] for r in R])},
              ["intercept"] + dn + ["pass rate", "confidence", "deepseek"])
    return res | {"n_tasks": int(task.max() + 1), "n_cond": len({r["cond"] for r in R})}


def stacked_model(T, suite, control="ctl-self", key=f"{MAIN}@10"):
    R = usable(T, key, f"ok:{suite}", f"ok:{control}")
    k = len(R)
    d, ps, cf, fm = z([r[key] for r in R]), z(logit([r["c"] for r in R], [r["n"] for r in R])), z([r["conf"] for r in R]), fam(R)
    ban = np.repeat([1.0, 0.0], k)
    two = lambda v: np.concatenate([v, v])
    X = np.column_stack([np.ones(2 * k), ban, two(d), two(ps), two(cf), two(fm), ban * two(d), ban * two(ps), ban * two(cf), ban * two(fm)])
    y = np.array([r[f"ok:{suite}"] for r in R] + [r[f"ok:{control}"] for r in R], float)
    n = np.array([r[f"n:{suite}"] for r in R] + [r[f"n:{control}"] for r in R], float)
    task, cond = codes([r["task"] for r in R]), codes([r["cond"] for r in R])
    res = fit(X, y, n, {"task": two(task).astype(int), "task:ban": np.concatenate([task, task + task.max() + 1]),
                        "condition": two(cond).astype(int), "pair": two(np.arange(k)).astype(int)},
              ["intercept", "ban", "diversity", "pass rate", "confidence", "deepseek", "ban:diversity",
               "ban:pass rate", "ban:confidence", "ban:deepseek"])
    return res | {"n_tasks": int(task.max() + 1), "n_cond": len(set(cond.tolist()))}


def condition_level(T, key=f"{MAIN}@10"):
    """One point per condition, on the tasks where every condition of its family has diversity."""
    out = {}
    for f in ("qwen", "deepseek"):
        F = [r for r in T if r["cond"].startswith(f)]
        cs = sorted({r["cond"] for r in F})
        by = {(r["cond"], r["task"]): r for r in F}
        ok = lambda r: r and r.get(key) is not None and r.get("ok:sban") is not None and r.get("ok:ctl-self") is not None
        ts = [t for t in sorted({r["task"] for r in F}) if all(ok(by.get((c, t))) for c in cs)]
        for c in cs:
            g = [by[c, t] for t in ts]
            m = lambda f: float(np.mean([f(r) for r in g])) if g else float("nan")
            out[c] = {"n_tasks": len(ts), "diversity": m(lambda r: r[key]), "pass@1": m(lambda r: r["c"] / r["n"]),
                      "ban success": m(lambda r: r["ok:sban"] / r["n:sban"]),
                      "self control": m(lambda r: r["ok:ctl-self"] / r["n:ctl-self"])}
    return out


# ------------------------------------------------------------------ self test

def _sim(seed):
    """Coverage check: known slopes, same shape as the real data."""
    rng = np.random.default_rng(seed)
    nt, nc = 150, 8
    task, cond = np.repeat(np.arange(nt), nc), np.tile(np.arange(nc), nt)
    x = rng.normal(size=(nt * nc, 2))
    x[:, 0] += 0.6 * x[:, 1]
    eta = -1 + 0.2 * x[:, 0] + 1.0 * x[:, 1] + rng.normal(0, 1, nt)[task] + rng.normal(0, 0.2, nc)[cond] + rng.normal(0, 0.6, nt * nc)
    y = rng.binomial(64, 1 / (1 + np.exp(-eta))).astype(float)
    r = fit(np.column_stack([np.ones(nt * nc), x]), y, np.full(nt * nc, 64.0), {"task": task, "condition": cond}, ["i", "a", "b"])
    a, b = r["coef"]["a"], r["coef"]["b"]
    return a["b"], a["lo"] <= 0.2 <= a["hi"], b["b"], b["lo"] <= 1.0 <= b["hi"]


# ------------------------------------------------------------------ report

def _job(j):
    kind, label, kw = j
    T = _job.T
    t0 = time.time()
    res = (main_model if kind == "main" else stacked_model)(kw.pop("rows", None) or T, **kw)
    return label, res | {"seconds": round(time.time() - t0, 1)}


def line(label, r, keys):
    c = [r["coef"][k] for k in keys]
    return f"| {label} | {r['n_obs']} / {r['n_tasks']} | " + " | ".join(
        f"{x['b']:+.3f} [{x['lo']:+.3f}, {x['hi']:+.3f}]" + (" *" if x["lo"] > 0 or x["hi"] < 0 else "") for x in c) + " |"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--selftest", action="store_true", help="only the simulation check of the model fit")
    a = ap.parse_args()
    ctx = mp.get_context("fork")
    if a.selftest:
        with ctx.Pool(a.procs) as pool:
            r = np.array(pool.map(_sim, range(60)), float)
        print(f"60 simulations: slope 0.2 -> mean {r[:, 0].mean():.3f}, 95% interval covers {r[:, 1].mean():.0%}; "
              f"slope 1.0 -> mean {r[:, 2].mean():.3f}, covers {r[:, 3].mean():.0%}")
        return
    out = a.root / "analysis" / "ban_regression"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    T = build(a.root, a.procs)
    with gzip.open(out / "table.jsonl.gz", "wt", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in T)
    conds = sorted({r["cond"] for r in T})
    print(f"{len(T)} rows, {len(conds)} conditions: {', '.join(conds)} ({time.time() - t0:.0f} s)", flush=True)

    J = [("main", f"{s} prompted", dict(suite=s)) for s in SUITES]
    J += [("main", f"{s} filtered", dict(suite=s, outcome="filtered")) for s in ("sban", "sban-syn")]
    J += [("main", f"{s} {o} split", dict(suite=s, outcome=o, split=True)) for s in ("sban", "sban-syn") for o in ("prompted", "filtered")]
    J += [("main", f"sban prompted m=20", dict(suite="sban", key=f"{MAIN}@20"))]
    J += [("main", f"sban prompted {k}", dict(suite="sban", key=f"{k}@10")) for k in MEASURES if k != MAIN]
    J += [("main", f"sban prompted only {f}", dict(suite="sban", rows=[r for r in T if r["cond"].startswith(f)])) for f in ("qwen", "deepseek")]
    J += [("main", f"sban prompted without {c}", dict(suite="sban", rows=[r for r in T if r["cond"] != c])) for c in conds]
    J += [("stack", f"{s} vs {c}", dict(suite=s, control=c)) for s in ("sban", "sban-syn") for c in ("ctl-self", "ctl-neutral")]
    J += [("stack", f"sban vs ctl-self {k}", dict(suite="sban", key=f"{k}@10")) for k in MEASURES if k != MAIN]
    J += [("stack", "sban vs ctl-self m=20", dict(suite="sban", key=f"{MAIN}@20"))]
    _job.T = T
    with ctx.Pool(a.procs) as pool:
        R = dict(pool.imap_unordered(_job, J, chunksize=1))
    C = condition_level(T)
    (out / "summary.json").write_text(json.dumps({"conditions": C, "models": R, "z_scored": True}, indent=1), encoding="utf-8")

    H = "| model | pairs / tasks | " 
    md = ["# Piece 3: does diversity predict success under a ban?", "",
          "Mixed-effects logistic regression; coefficients are log-odds per SD with 95% intervals, * = excludes 0. "
          f"Diversity = {MAIN} among 10 correct programs of half A unless stated. See the script for the model.", "",
          "## Main models", "", H + "diversity | pass rate | confidence |", "|---|---|---|---|---|"]
    three = ["diversity", "pass rate", "confidence"]
    md += [line(k, R[k], three) for k in [f"{s} prompted" for s in SUITES] + ["sban filtered", "sban-syn filtered"]]
    md += ["", "## Beyond the harmless-constraint control", "", H + "diversity under control | ban:diversity |", "|---|---|---|---|"]
    md += [line(k, R[k], ["diversity", "ban:diversity"]) for k in R_order(R, " vs ")]
    md += ["", "## Between tasks and within a task (across models)", "", H + "between tasks | within task |", "|---|---|---|---|"]
    md += [line(k, R[k], ["diversity between tasks", "diversity within task"]) for k in R_order(R, " split")]
    md += ["", "## Checks (sban, prompted)", "", H + "diversity | pass rate | confidence |", "|---|---|---|---|---|"]
    md += [line(k, R[k], three) for k in sorted(R) if k.startswith("sban prompted ") and "split" not in k]
    md += ["", "## One point per condition (tasks measurable in every condition of the family)", "",
           "| condition | tasks | diversity | pass@1 | ban success | self control | ban / control |", "|---|---|---|---|---|---|---|"]
    md += [f"| {c} | {v['n_tasks']} | {v['diversity']:.2f} | {v['pass@1']:.3f} | {v['ban success']:.3f} | {v['self control']:.3f} | "
           f"{v['ban success'] / v['self control']:.3f} |" for c, v in C.items()]
    (out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"({time.time() - t0:.0f} s)")


def R_order(R, s):
    return sorted(k for k in R if s in k)


if __name__ == "__main__":
    main()
