"""Checks asked for by the outside review of 23 Dec 2026 (post hoc, no new sampling).

A  Obedience: does the ban prompt change what the model writes? Use of the banned feature and
   correct-and-ban-free share, without a ban (runs/py, 256 samples) and with it (runs/sban, 64).
   If the prompt is ignored, success under the ban equals the free correct-and-ban-free share.
B  Binding bans: H-narrow vs H-wide on tasks where the models' own correct programs mostly use the
   banned feature. The share is pooled over the two models so the subset favours neither.
C  Regression of analysis/ban_regression.py on binding pairs and on algorithm-type bans.
D  Reliability of diversity: half A vs half B of the free samples, raw and after the covariates.
E  Confidence of the greedy answer when the model really switched away from the banned feature.
Intervals: 95% bootstrap over tasks (the same resampled tasks for every condition).

  python analysis/review_checks.py --root <COLLAPSE_ROOT> [--procs 14] [--boot 4000]
Needs scipy. Read-only on tasks/ and runs/; writes <root>/analysis/review_checks/.
"""
import argparse
import json
import math
import multiprocessing as mp
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ban_regression as br  # noqa: E402

ALGO = {"c:dict", "c:sort", "c:set", "m:collections", "c:recursion", "m:heapq", "m:bisect", "m:itertools"}
PAIRS = {"qwen": ("qwen.hwide/step-000528", "qwen.hnarrow/step-000528"),
         "deepseek": ("deepseek.hwide/step-000525", "deepseek.hnarrow/step-000525")}


def _task(item):
    """Free samples of one task: uses the banned feature? correct? plus diversity of half B."""
    from collapse import prompts
    from collapse.diversity.features import describe, violates
    from collapse.diversity.metrics import HumanSpace, task_diversity

    task, codes, runs, D = item
    f, cache, out = task["ban"]["feature"], {}, []

    def d(text):
        code = prompts.extract_code(text) or ""
        if code not in cache:
            cache[code] = describe(code)
        return code, cache[code]

    hs = HumanSpace([frozenset(describe(c)["approach"]) for c in codes], D["tau"], D["rare"])
    for cond, (texts, passes, g_free, g_ban) in runs.items():
        ds = [d(t) for t in texts]
        use = np.array([not c or violates(set(x["approach"]), f) for c, x in ds])
        ok = np.array(passes, bool)
        B = [ds[i][1] for i in range(1, len(ds), 2) if ok[i]]
        dv = task_diversity(B, hs, 10, D["reps"], D["kl_alpha"], D["seed"])
        (c0, x0), (c1, x1) = d(g_free), d(g_ban)
        out.append({"task": task["task_id"], "cond": cond, "feature": f, "n": len(ok), "c": int(ok.sum()),
                    "use": float(use.mean()), "c_avoid": int((ok & ~use).sum()),
                    "divB": dv["distinct_approach"] if dv else None,
                    "g_use_free": bool(not c0 or violates(set(x0["approach"]), f)),
                    "g_use_ban": bool(not c1 or violates(set(x1["approach"]), f)), "g_same": c0 == c1})
    return out


def build(root, procs):
    from collapse.config import load
    from collapse.io import read_jsonl

    cfg = load()
    D = {k: cfg.diversity[k] for k in ("tau", "rare", "reps", "kl_alpha", "seed")}
    j1 = list(cfg.score.temperatures).index(1.0)
    T = br_table(root)
    conds = sorted({r["cond"] for r in T})
    tasks = {t["task_id"]: t for t in read_jsonl(root / "tasks/sban.jsonl")}
    per, ban = {t: {} for t in tasks}, {}
    for c in conds:
        py, sb = root / "runs/py" / c, root / "runs/sban" / c
        J = {r["task_id"]: r["passes"] for r in read_jsonl(py / "judged.jsonl.gz")}
        g0 = {r["task_id"]: r["text"] for r in read_jsonl(py / "greedy.jsonl")}
        g1 = {r["task_id"]: r["text"] for r in read_jsonl(sb / "greedy.jsonl")}
        for r in read_jsonl(py / "samples.jsonl.gz"):
            if r["task_id"] in per:
                per[r["task_id"]][c] = (r["texts"], J[r["task_id"]], g0[r["task_id"]], g1[r["task_id"]])
        P0 = {r["task_id"]: bool(r["greedy_pass"]) for r in read_jsonl(py / "judged.jsonl.gz")}
        conf = {}
        for s in ("py", "sban"):
            f = root / "analysis/ban_calibration/scores" / f"{s}__{c.replace('/', '__')}.jsonl.gz"
            conf[s] = {r["task_id"]: math.exp(r["lp"][j1] / r["ntok"]) for r in read_jsonl(f)} if f.exists() else {}
        S = {r["task_id"]: r for r in read_jsonl(root / "runs/ctl-self" / c / "per_task.jsonl.gz")}
        for r in read_jsonl(sb / "judged.jsonl.gz"):
            t, p, q = r["task_id"], np.array(r["passes"], bool), np.array(r["compliant"], bool)
            ban[c, t] = {"b_use": float((~q).mean()), "b_succ": float((p & q).mean()), "b_pass": float(p.mean()),
                         "g_ok_free": P0[t], "g_pass_ban": bool(r["greedy_pass"]),
                         "self": S[t]["success"] if t in S else None,
                         "conf_free": conf["py"].get(t), "conf_ban": conf["sban"].get(t)}
    items = [(tasks[r["task_id"]], [s["code"] for s in r["solutions"]], per[r["task_id"]], D)
             for r in read_jsonl(root / "tasks/humans.jsonl.gz") if r["task_id"] in tasks]
    with mp.get_context("fork").Pool(procs) as pool:
        rows = [x | ban[x["cond"], x["task"]] for xs in pool.imap_unordered(_task, items, chunksize=2) for x in xs]
    return sorted(rows, key=lambda r: (r["cond"], r["task"])), T, conds


def br_table(root):
    from collapse.io import read_jsonl
    return list(read_jsonl(root / "analysis/ban_regression/table.jsonl.gz"))


def boot(f, n, reps, seed=0):
    rng = np.random.default_rng(seed)
    est = np.atleast_1d(f(np.arange(n)))
    with np.errstate(all="ignore"):
        B = np.array([np.atleast_1d(f(rng.integers(0, n, n))) for _ in range(reps)])
    return [{"est": float(e), "lo": float(a), "hi": float(b), "se": float(s)} for e, a, b, s in
            zip(est, np.nanquantile(B, .025, 0), np.nanquantile(B, .975, 0), np.nanstd(B, 0))]


def ci(x, d=3):
    return f"{x['est']:+.{d}f} [{x['lo']:+.{d}f}, {x['hi']:+.{d}f}]" + (" *" if x["lo"] > 0 or x["hi"] < 0 else "")


def grid(R, conds, k, ids):
    by = {(r["cond"], r["task"]): r for r in R}
    return np.array([[np.nan if by[c, t][k] is None else by[c, t][k] for c in conds] for t in ids], float)


def obedience(R, conds, ids, reps):
    g = lambda k: grid(R, conds, k, ids)
    free = g("c_avoid") / g("n")
    cols = [g("use"), g("b_use"), free, g("b_succ"), g("c") / g("n"), g("b_pass")]

    def f(i):
        u0, u1, f0, s1, p0, p1 = (c[i].mean(0) for c in cols)
        M = np.array([u0, u1, u1 - u0, f0, s1, s1 - f0, f0 / (1 - u0), s1 / (1 - u1), p0, p1])
        return np.column_stack([M, M.mean(1)]).ravel()
    r, w = boot(f, len(ids), reps), len(conds) + 1
    keys = ["use_free", "use_ban", "d_use", "free_share", "ban_success", "d_success", "acc_avoid_free", "acc_avoid_ban", "pass_free", "pass_ban"]
    return {c: {k: r[a * w + b] for a, k in enumerate(keys)} for b, c in enumerate(conds + ["average"])}


def pair_test(R, pairs, ids, reps):
    """narrow - wide, averaged over the given families, same tasks."""
    W, N = [p[0] for p in pairs], [p[1] for p in pairs]
    ids = [t for t in ids if not np.isnan(grid(R, W + N, "self", [t])).any()]
    G = {k: (grid(R, W, k, ids), grid(R, N, k, ids)) for k in ("b_succ", "self", "c", "n")}

    def f(i):
        m = {k: (a[i].mean(0), b[i].mean(0)) for k, (a, b) in G.items()}
        (bw, bn), (sw, sn), (cw, cn), (nw, nn) = m["b_succ"], m["self"], m["c"], m["n"]
        return np.array([(bn - bw).mean(), ((sn - bn) - (sw - bw)).mean(), (cn / nn - cw / nw).mean(),
                         (bw / sw).mean(), (bn / sn).mean(), (bn / sn - bw / sw).mean(), (sw - bw).mean()])
    return {"n": len(ids)} | dict(zip(["success", "cost", "pass", "keep_wide", "keep_narrow", "d_keep", "cost_wide"], boot(f, len(ids), reps)))


def reliability(R, T):
    B = {(r["cond"], r["task"]): r["divB"] for r in R}
    X = [r for r in T if r["distinct_approach@10"] is not None and r["conf"] is not None and B.get((r["cond"], r["task"])) is not None]
    a = np.array([r["distinct_approach@10"] for r in X]); b = np.array([B[r["cond"], r["task"]] for r in X])
    cov = np.column_stack([np.ones(len(X)), br.logit([r["c"] for r in X], [r["n"] for r in X]), [r["conf"] for r in X], br.fam(X)])
    dum = lambda k: np.eye(len({r[k] for r in X}))[br.codes([r[k] for r in X])]
    res = lambda y, M: y - M @ np.linalg.lstsq(M, y, rcond=None)[0]
    cc = lambda M: float(np.corrcoef(res(a, M), res(b, M))[0, 1])
    return {"n": len(X), "raw": float(np.corrcoef(a, b)[0, 1]), "given covariates": cc(cov),
            "given covariates, task and condition": cc(np.column_stack([cov, dum("task"), dum("cond")]))}


def confidence(R, conds, reps):
    conds = [c for c in conds if any(r["cond"] == c and r["conf_ban"] is not None for r in R)]
    ids = sorted({r["task"] for r in R})
    g = {k: grid(R, conds, k, ids) for k in ("conf_free", "conf_ban", "g_use_free", "g_use_ban", "g_same", "g_ok_free", "g_pass_ban")}
    u0, u1 = g["g_use_free"] > 0, g["g_use_ban"] > 0
    groups = {"all": u0 | True, "switched: used it, then avoided it": u0 & ~u1, "kept using it": u0 & u1,
              "never used it": ~u0 & ~u1, "avoids it under the ban": ~u1}
    dc, s0, s1 = g["conf_ban"] - g["conf_free"], g["g_ok_free"], g["g_pass_ban"] * ~u1
    out = {}
    for name, m in groups.items():
        def f(i):
            k = m[i].sum(0)
            av = lambda x: np.nanmean((x[i] * m[i]).sum(0) / k)
            return np.array([av(dc), av(s0), av(s1), av(s1 - s0), av(g["g_same"])])
        out[name] = {"pairs": int(m.sum()), "of": int(m.size)} | dict(zip(["d_conf", "ok_free", "ok_ban", "d_ok", "same"], boot(f, len(ids), reps)))
    return {"conds": conds, "groups": out}


def share_model(T, suite, lo, hi, with_share):
    """Main regression on pairs whose use share (half A) is in [lo, hi], optionally with the
    log-odds that a correct free program (both halves) already avoids the feature as a predictor."""
    R = [r for r in br.usable(T, "distinct_approach@10", f"ok:{suite}") if lo <= 1 - r[f"avoidA:{suite}"] / r["cA"] <= hi]
    cols = [br.z([r["distinct_approach@10"] for r in R]), br.z(br.logit([r["c"] for r in R], [r["n"] for r in R])),
            br.z([r["conf"] for r in R]), br.fam(R)]
    names = ["intercept", "diversity", "pass rate", "confidence", "deepseek"]
    av = br.logit([r[f"avoidA:{suite}"] + r[f"avoidB:{suite}"] for r in R], [r["c"] for r in R])
    if with_share == "exact":   # success expected if the prompt were ignored, linear and squared
        e = br.z(br.logit([r[f"avoidA:{suite}"] + r[f"avoidB:{suite}"] for r in R], [r["n"] for r in R]))
        cols += [e, br.z(e * e)]; names += ["expected if ignored", "squared"]
    elif with_share:
        cols.append(br.z(av)); names.append("already avoids")
    task = br.codes([r["task"] for r in R])
    out = br.fit(np.column_stack([np.ones(len(R))] + cols), np.array([r[f"ok:{suite}"] for r in R], float),
                 np.array([r[f"n:{suite}"] for r in R], float), {"task": task, "condition": br.codes([r["cond"] for r in R])}, names)
    return out | {"n_tasks": int(task.max() + 1), "r_div_avoid": float(np.corrcoef(cols[0], av)[0, 1])}


def _job(j):
    part, label, f, args = j
    return part, label, f(*args)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--procs", type=int, default=14)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--cache", type=Path, help="keep the slow table here (delete it if runs/ change)")
    a = ap.parse_args()
    t0 = time.time()
    if a.cache and a.cache.exists():
        R, T, conds = pickle.loads(a.cache.read_bytes())
    else:
        R, T, conds = build(a.root, a.procs)
        if a.cache:
            a.cache.write_bytes(pickle.dumps((R, T, conds)))
    T_all, T = T, [r for r in T if "ok:sban" in r]
    print(f"{len(R)} pairs, {len(conds)} conditions ({time.time() - t0:.0f} s)", flush=True)
    by = {(r["cond"], r["task"]): r for r in R}
    ids = sorted({r["task"] for r in R})
    feat = {r["task"]: r["feature"] for r in R}
    # consistency with the regression table, which counted the same samples separately
    bad = sum(r["avoidA:sban"] + r["avoidB:sban"] != by[r["cond"], r["task"]]["c_avoid"] for r in T)
    print(f"pairs whose ban-free correct count differs from the regression table: {bad}")

    def share(cs, t):
        c, v = sum(by[x, t]["c"] for x in cs), sum(by[x, t]["c_avoid"] for x in cs)
        return 1 - v / c if c >= 10 else None
    bind = lambda cs, lo: [t for t in ids if (share(cs, t) or 0) >= lo]
    algo = [t for t in ids if feat[t] in ALGO]

    allc = bind(conds, .5)
    J = [("obedience", "all", obedience, (R, conds, ids, a.boot)),
         ("obedience", "binding (pooled share >= 0.5)", obedience, (R, conds, allc, a.boot)),
         ("confidence", "all", confidence, (R, conds, a.boot))]
    for fam, ps in {"qwen": [PAIRS["qwen"]], "deepseek": [PAIRS["deepseek"]], "both": list(PAIRS.values())}.items():
        cs = [c for p in ps for c in p]
        for name, sub in {"all": ids, "measurable (>= 10 correct)": [t for t in ids if share(cs, t) is not None], "binding >= 0.5": bind(cs, .5),
                          "binding >= 0.8": bind(cs, .8), "algorithm-type bans": algo}.items():
            J.append(("pairs", f"{fam} | {name}", pair_test, (R, ps, sub, a.boot)))

    use_a = lambda r: 1 - r["avoidA:sban"] / r["cA"] if r["cA"] else 0
    subs = {"all": T, "binding >= 0.5": [r for r in T if use_a(r) >= .5], "binding >= 0.8": [r for r in T if use_a(r) >= .8],
            "not binding < 0.5": [r for r in T if use_a(r) < .5], "algorithm-type bans": [r for r in T if feat.get(r["task"]) in ALGO]}
    J += [("regression", f"{k} | {n}", f, (v, "sban")) for k, v in subs.items() for n, f in (("main", br.main_model), ("stack", br.stacked_model))]
    J += [("share", f"{s}|{lo}-{hi}|{w}", share_model, (T_all, s, lo, hi, w)) for s in ("sban", "sban-syn")
          for lo, hi in ((0, 1), (.3, 1), (.5, 1), (.7, 1), (0, .5)) for w in (False, True, "exact")]
    J.sort(key=lambda j: j[0] != "regression")   # slowest first
    with mp.get_context("fork").Pool(a.procs) as pool:
        done = {(p, k): v for p, k, v in pool.imap_unordered(_job, J, chunksize=1)}
    out = {p: {k: done[p, k] for q, k, *_ in J if q == p} for p in ("obedience", "pairs", "regression", "share")}
    out["obedience"]["binding (pooled share >= 0.5)"]["n"] = len(allc)
    out["confidence"] = done["confidence", "all"]
    out["reliability"] = reliability(R, T)

    d = a.root / "analysis/review_checks"
    d.mkdir(parents=True, exist_ok=True)
    (d / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    md = ["# Checks after the outside review (post hoc)", "",
          "Approach bans only. 95% intervals, * = excludes 0. Definitions: analysis/review_checks.py.", ""]
    for name, O in out["obedience"].items():
        md += [f"## A. Does the ban prompt change what is written? Tasks: {name} ({O.get('n', len(ids))})", "",
               "| condition | uses feature: free -> ban | change | correct and ban-free: free -> ban | change | correct if avoided: free -> ban |", "|---|---|---|---|---|---|"]
        md += [f"| {c} | {v['use_free']['est']:.3f} -> {v['use_ban']['est']:.3f} | {ci(v['d_use'])} | {v['free_share']['est']:.3f} -> {v['ban_success']['est']:.3f} | "
               f"{ci(v['d_success'])} | {v['acc_avoid_free']['est']:.3f} -> {v['acc_avoid_ban']['est']:.3f} |" for c, v in O.items() if c != "n"] + [""]
    md += ["## B. H-narrow minus H-wide on binding bans", "", "kept = success under the ban / success under the self-evident control", "",
           "| family and tasks | n | success | extra ban cost | pass@1 | kept: wide, narrow | kept, narrow - wide | ban cost of wide |", "|---|---|---|---|---|---|---|---|"]
    md += [f"| {k} | {v['n']} | {ci(v['success'])} | {ci(v['cost'])} | {ci(v['pass'])} | {v['keep_wide']['est']:.2f}, {v['keep_narrow']['est']:.2f} | {ci(v['d_keep'])} | {v['cost_wide']['est']:.3f} |"
           for k, v in out["pairs"].items()]
    md += ["", "## C. Regression (log-odds per SD)", "", "| pairs used | pairs / tasks | diversity | beyond the self-evident control |", "|---|---|---|---|"]
    q = lambda x: ci({"est": x["b"], "lo": x["lo"], "hi": x["hi"]}) + f" (se {x['se']:.3f})"
    for k in subs:
        m, s = out["regression"][f"{k} | main"], out["regression"][f"{k} | stack"]
        md += [f"| {k} | {m['n_obs']} / {m['n_tasks']} | {q(m['coef']['diversity'])} | {q(s['coef']['ban:diversity'])} |"]
    md += ["", "### Is it diversity, or already writing ban-free programs?", "",
           "Second model adds the log-odds that a correct free program already avoids the feature.", "",
           "| suite | use share of the pair | pairs / tasks | diversity | diversity, given already avoids | diversity, given expected success if ignored (with square) | already avoids | r(diversity, avoids) |", "|---|---|---|---|---|---|---|---|"]
    for k in [k for k in out["share"] if k.endswith("False")]:
        m, w = out["share"][k], out["share"][k.replace("False", "True")]
        su, rg, _ = k.split("|")
        md += [f"| {su} | {rg} | {m['n_obs']} / {m['n_tasks']} | {q(m['coef']['diversity'])} | {q(w['coef']['diversity'])} | {q(out['share'][k.replace('False', 'exact')]['coef']['diversity'])} | {q(w['coef']['already avoids'])} | {m['r_div_avoid']:+.2f} |"]
    md += ["", "## D. Split-half reliability of diversity (10 programs per half)", ""] + [f"- {k}: {v:.3f}" if k != "n" else f"- pairs: {v}" for k, v in out["reliability"].items()]
    C = out["confidence"]
    md += ["", f"## E. Greedy confidence, by what the model did ({len(C['conds'])} scored conditions, equal weight)", "",
           "| group | pairs | confidence change | correct: free -> correct and ban-free: ban | change | identical program |", "|---|---|---|---|---|---|"]
    md += [f"| {k} | {v['pairs']} of {v['of']} | {ci(v['d_conf'])} | {v['ok_free']['est']:.3f} -> {v['ok_ban']['est']:.3f} | {ci(v['d_ok'])} | {v['same']['est']:.2f} |" for k, v in C["groups"].items()]
    (d / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
