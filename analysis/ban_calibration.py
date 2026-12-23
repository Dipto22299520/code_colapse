"""Plan v2, piece 4: does confidence notice when the favourite route is banned?

Compares each model with itself on the same tasks: greedy answer without a constraint (runs/py)
and with one (sban = approach bans, sban-syn = syntax bans, ctl-self = a ban that is met anyway,
ctl-neutral = a harmless sentence).

  success      the greedy answer passes the tests and does not use the banned feature
  confidence   exp(mean token log-probability) of the greedy answer (analysis/ban_score.py), for
               the conditions whose weights were at hand; "seq" is the whole-answer probability
  agreement    chance that two of 64 samples use the same approach set (all samples, right or
               wrong). This is an inverse diversity measure, reported next to confidence.
Reported: change in confidence and success; ECE raw and after a temperature fitted per model
(T by likelihood on half the tasks, ECE on the other half, averaged over random splits);
confident-but-stuck rate = share of ban failures whose confidence is at or above the model's own
upper quartile without a ban on those tasks; AUROC of each signal for success under the ban.
Averages over conditions weigh each condition equally. Intervals: 95% bootstrap over tasks, the
same resampled tasks in every condition.

  python analysis/ban_calibration.py --root <COLLAPSE_ROOT> [--procs 12] [--boot 1000]
      released models (*/base) -> summary.{md,json}
  python analysis/ban_calibration.py --root <COLLAPSE_ROOT> --tuned
      Qwen and its three tuned checkpoints, with paired contrasts -> summary_tuned.{md,json}
CPU only (numpy). Reads tasks/, runs/ and analysis/ban_calibration/scores/.
"""
import argparse
import json
import math
import multiprocessing as mp
import time
from collections import Counter
from pathlib import Path

import numpy as np

SUITES = ("sban", "sban-syn", "ctl-self", "ctl-neutral")
N_AGREE = 64


def _load(job):
    """One (suite, condition): per task success, violation, sampled success, agreement, confidence."""
    from collapse import prompts
    from collapse.diversity.features import describe, violates
    from collapse.io import read_jsonl

    root, s, cond = job
    run = root / "runs" / s / cond
    if not (run / "judged.jsonl.gz").exists():
        return job[1:], None
    tasks = {t["task_id"]: t for t in read_jsonl(root / "tasks" / ("eval.jsonl" if s == "py" else f"{s}.jsonl"))}
    greedy = {r["task_id"]: r["text"] for r in read_jsonl(run / "greedy.jsonl")}
    texts = {r["task_id"]: r["texts"] for r in read_jsonl(run / "samples.jsonl.gz")}
    f = root / "analysis/ban_calibration/scores" / f"{s}__{cond.replace('/', '__')}.jsonl.gz"
    conf = {r["task_id"]: r for r in read_jsonl(f)} if f.exists() else {}
    cache, out = {}, {}

    def approach(code):
        if code not in cache:
            d = describe(code or "")
            cache[code] = (frozenset(d["approach"]), d["ast_hash"].startswith("unparsable"))
        return cache[code]

    for r in read_jsonl(run / "judged.jsonl.gz"):
        t = r["task_id"]
        ban = tasks[t].get("ban")
        comp = r["compliant"] or [True] * len(r["passes"])
        g = prompts.program(tasks[t], greedy[t])
        viol = bool(ban) and (not g or violates(set(approach(g)[0]), ban["feature"]))
        c = Counter()
        for i, x in enumerate(texts[t][:N_AGREE]):
            a, broken = approach(prompts.program(tasks[t], x))
            c[("unparsable", i) if broken else a] += 1
        n = sum(c.values())
        z = conf.get(t)
        out[t] = {"ok": bool(r["greedy_pass"]) and not viol, "viol": viol,
                  "rate": sum(p and q for p, q in zip(r["passes"], comp)) / len(r["passes"]),
                  "agree": sum(v * (v - 1) for v in c.values()) / (n * (n - 1)),
                  "tok": [math.exp(l / z["ntok"]) for l in z["lp"]] if z else None,
                  "seq": [math.exp(l) for l in z["lp"]] if z else None}
    return job[1:], out


def auroc(y, x):
    """Chance that a success gets a higher score than a failure (ties count half)."""
    y = np.asarray(y, bool)
    if y.all() or not y.any():
        return np.nan
    u, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    rank = (np.cumsum(cnt) - (cnt - 1) / 2)[inv]
    k = y.sum()
    return (rank[y].sum() - k * (k + 1) / 2) / (k * (len(y) - k))


def ece(conf, y, bins=10):
    b = np.minimum((conf * bins).astype(int), bins - 1)
    return np.abs(np.bincount(b, conf - y, minlength=bins)).sum() / len(y)


def nll(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -np.mean(np.where(y, np.log(p), np.log(1 - p)), axis=0)


def boot(f, n, reps, seed=0):
    """f(task indices) -> vector; estimate and 95% interval for each entry."""
    rng = np.random.default_rng(seed)
    est = np.atleast_1d(f(np.arange(n)))
    B = np.array([np.atleast_1d(f(rng.integers(0, n, n))) for _ in range(reps)])
    return [{"est": float(e), "lo": float(l), "hi": float(h)}
            for e, l, h in zip(est, np.nanquantile(B, .025, 0), np.nanquantile(B, .975, 0))]


def logistic(X, y, ridge=1e-3):
    b = np.zeros(X.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        H = X.T * (p * (1 - p)) @ X + ridge * np.eye(len(b))
        step = np.linalg.solve(H, X.T @ (y - p) - ridge * b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return b


def arrays(D, s, conds, need_conf=True):
    """{name: tasks x conditions array} for suite s and for the same tasks without a constraint."""
    ids = sorted(D[(s, conds[0])])
    A = {"ids": ids}
    for tag, suite in (("b", s), ("u", "py")):
        for k in ("ok", "viol", "rate", "agree") + (("tok", "seq") if need_conf else ()):
            A[f"{tag}_{k}"] = np.array([[D[(suite, c)][t][k] for c in conds] for t in ids], float)
    return A


def section(job):
    name, kw = job
    return name, globals()["sec_" + name.split(":")[0]](**kw)


def sec_change(s, conds, reps):
    """Confidence and success, without -> with the constraint, per condition and on average."""
    A, j = arrays(G["D"], s, conds), G["j1"]
    cols = [A["u_tok"][..., j], A["b_tok"][..., j], A["u_ok"], A["b_ok"], A["u_agree"], A["b_agree"]]

    def f(i):
        M = np.array([c[i].mean(0) for c in cols])                      # 6 x conditions
        M = np.vstack([M, M[1] - M[0], M[3] - M[2], M[5] - M[4]])
        return np.column_stack([M, M.mean(1)]).ravel()
    r = boot(f, len(A["ids"]), reps)
    keys = ["conf_u", "conf_b", "ok_u", "ok_b", "agree_u", "agree_b", "d_conf", "d_ok", "d_agree"]
    w = len(conds) + 1
    return {"n": len(A["ids"]), **{c: {k: r[a * w + b] for a, k in enumerate(keys)} for b, c in enumerate(conds + ["average"])}}


def sec_excess(s, conds, reps, control):
    """(change under s) - (change under the control), on the tasks both have."""
    D, j = G["D"], G["j1"]
    ids = sorted(set(D[(s, conds[0])]) & set(D[(control, conds[0])]))
    get = lambda x, k: np.array([[D[(x, c)][t][k][j] if k == "tok" else D[(x, c)][t][k] for c in conds] for t in ids], float)
    dc, do = get(s, "tok") - get(control, "tok"), get(s, "ok") - get(control, "ok")
    r = boot(lambda i: np.concatenate([dc[i].mean(0), [dc[i].mean()], do[i].mean(0), [do[i].mean()]]), len(ids), reps)
    w = len(conds) + 1
    return {"n": len(ids), **{c: {"conf": r[b], "ok": r[w + b]} for b, c in enumerate(conds + ["average"])}}


def sec_ece(s, conds, reps, splits=100):
    A, T, j = arrays(G["D"], s, conds), G["temps"], G["j1"]
    n, out = len(A["ids"]), {}
    for kind in ("tok", "seq"):
        U, B = A[f"u_{kind}"], A[f"b_{kind}"]
        raw = boot(lambda i: np.concatenate([
            u := np.array([ece(U[i, c, j], A["u_ok"][i, c]) for c in range(len(conds))]),
            b := np.array([ece(B[i, c, j], A["b_ok"][i, c]) for c in range(len(conds))]), b - u, [(b - u).mean()]]), n, reps)
        k = len(conds)
        rng = np.random.default_rng(0)
        ts = np.zeros((splits, k, 3)); picked = np.zeros((splits, k, 2))
        for q in range(splits):
            p = rng.permutation(n); fit, ev = p[:n // 2], p[n // 2:]
            for c in range(k):
                a = int(np.argmin(nll(U[fit, c], A["u_ok"][fit, c][:, None])))
                e = int(np.argmin(nll(B[fit, c], A["b_ok"][fit, c][:, None])))
                ts[q, c] = ece(U[ev, c, a], A["u_ok"][ev, c]), ece(B[ev, c, a], A["b_ok"][ev, c]), ece(B[ev, c, e], A["b_ok"][ev, c])
                picked[q, c] = T[a], T[e]
        out[kind] = {c: {"raw_u": raw[b], "raw_b": raw[k + b], "raw_diff": raw[2 * k + b],
                         "ts_u": float(ts[:, b, 0].mean()), "ts_b_T_from_u": float(ts[:, b, 1].mean()),
                         "ts_b_T_from_b": float(ts[:, b, 2].mean()), "T_u": float(np.median(picked[:, b, 0])),
                         "T_b": float(np.median(picked[:, b, 1]))} for b, c in enumerate(conds)}
        out[kind]["average_raw_diff"] = raw[3 * k]
    return {"n": n, "T_max": T[-1], **out}


def sec_stuck(s, conds, reps):
    """Share of failures with confidence in the model's normal upper quartile (chance level: 25%
    of all answers without a ban), and the same for answers that only fail because of the ban."""
    A, j = arrays(G["D"], s, conds), G["j1"]
    U, B, uo, bo, v = A["u_tok"][..., j], A["b_tok"][..., j], A["u_ok"] > 0, A["b_ok"] > 0, A["b_viol"] > 0
    m = lambda x, sel: x[sel].mean() if sel.any() else np.nan

    def f(i):
        R = []
        for c in range(len(conds)):
            u, b, o, k, w = U[i, c], B[i, c], uo[i, c], bo[i, c], v[i, c]
            q, qb = np.quantile(u, .75), np.quantile(b, .75)
            R.append([m(b >= q, ~k), m(u >= q, ~o), m(b >= qb, ~k), m(b >= q, o & ~k), m(b >= q, o & k), m(b, o & ~k), m(u, o & ~k),
                      m(b, o & k), m(u, o & k), m(b, w), m(b, ~w), (o & ~k).mean(), m(~k, o)])
        R = np.array(R)
        return np.vstack([R, np.nanmean(R, 0)]).ravel()
    r = boot(f, len(A["ids"]), reps)
    keys = ["fail_high_b", "fail_high_u", "fail_top_quartile_of_ban", "lost_high_b", "kept_high_b", "lost_conf_b", "lost_conf_u",
            "kept_conf_b", "kept_conf_u", "conf_violating", "conf_complying", "share_lost", "lost_given_solved"]
    w = len(keys)
    return {"n": len(A["ids"]), "n_lost": {c: int((uo & ~bo)[:, b].sum()) for b, c in enumerate(conds)},
            **{c: {k: r[b * w + a] for a, k in enumerate(keys)} for b, c in enumerate(conds + ["average"])}}


def sec_predict(s, conds, reps, solved, conf):
    """AUROC for greedy success under s. solved: only tasks the model solves without a constraint."""
    A, j = arrays(G["D"], s, conds, conf), G["j1"]
    X = {"pass rate without": A["u_rate"], "agreement without": A["u_agree"], "agreement under": A["b_agree"],
         "agreement change": A["b_agree"] - A["u_agree"]}
    if conf:
        X |= {"confidence without": A["u_tok"][..., j], "confidence under": A["b_tok"][..., j],
              "confidence change": A["b_tok"][..., j] - A["u_tok"][..., j]}
    y, sel = A["b_ok"] > 0, (A["u_ok"] > 0) if solved else np.ones_like(A["u_ok"], bool)

    def f(i):
        R = np.array([[auroc(y[i, c][sel[i, c]], x[i, c][sel[i, c]]) for c in range(len(conds))] for x in X.values()])
        return np.nanmean(R, 1)
    r = boot(f, len(A["ids"]), reps)
    return {"n_pairs": int(sel.sum()), "success": float(y[sel].mean()), **dict(zip(X, r))}


def sec_logit(s, conds, reps):
    """Success ~ model + pass rate without + confidence without + confidence change (per SD)."""
    A, j = arrays(G["D"], s, conds), G["j1"]
    z = lambda x: (x - x.mean()) / x.std()
    r64 = np.log((A["u_rate"] * 256 + .5) / (256 - A["u_rate"] * 256 + .5))
    X = np.stack([z(r64), z(A["u_tok"][..., j]), z(A["b_tok"][..., j] - A["u_tok"][..., j])]
                 + [np.broadcast_to(np.arange(len(conds)) == c, r64.shape).astype(float) for c in range(len(conds))], -1)
    f = lambda i: logistic(X[i].reshape(-1, X.shape[-1]), A["b_ok"][i].ravel())[:3]
    return {"n_pairs": int(A["b_ok"].size), **dict(zip(["pass rate", "confidence without", "confidence change"], boot(f, len(A["ids"]), min(reps, 500))))}


def sec_contrast(s, conds, reps, pairs):
    """a minus b on the same tasks: level under s, change from no constraint, and (for the bans)
    change beyond ctl-self."""
    D, j = G["D"], G["j1"]
    ids = sorted(D[(s, conds[0])])
    if s.startswith("sban"):
        ids_c = [t for t in ids if t in D[("ctl-self", conds[0])]]
    get = lambda x, k, I: np.array([[D[(x, c)][t][k][j] if k == "tok" else D[(x, c)][t][k] for c in conds] for t in I], float)
    ix = [(conds.index(a), conds.index(b)) for a, b in pairs]
    d = lambda v: np.array([v[a] - v[b] for a, b in ix])
    U, B, uo, bo = get("py", "tok", ids), get(s, "tok", ids), get("py", "ok", ids), get(s, "ok", ids)

    def f(i):
        eu, eb = (np.array([ece(X[i, c], y[i, c]) for c in range(len(conds))]) for X, y in ((U, uo), (B, bo)))
        return np.concatenate([d(U[i].mean(0)), d(B[i].mean(0)), d((B - U)[i].mean(0)), d(uo[i].mean(0)), d(bo[i].mean(0)),
                               d((bo - uo)[i].mean(0)), d(eb - eu)])
    r = boot(f, len(ids), reps)
    keys = ["conf_u", "conf_b", "d_conf", "ok_u", "ok_b", "d_ok", "d_ece"]
    out = {f"{a} - {b}": {k: r[m * len(pairs) + q] for m, k in enumerate(keys)} for q, (a, b) in enumerate(pairs)}
    if s.startswith("sban"):
        E = [get(s, k, ids_c) - get("ctl-self", k, ids_c) for k in ("tok", "ok")]
        r = boot(lambda i: np.concatenate([d(e[i].mean(0)) for e in E]), len(ids_c), reps)
        for q, (a, b) in enumerate(pairs):
            out[f"{a} - {b}"] |= {"x_conf": r[q], "x_ok": r[len(pairs) + q]}
    return {"n": len(ids), **out}


G = {}


def _init(d):
    G.update(d)


def fmt(e, d=3, star=False):
    return f"{e['est']:+.{d}f} [{e['lo']:+.{d}f}, {e['hi']:+.{d}f}]" + (" *" if star and (e["lo"] > 0 or e["hi"] < 0) else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--tuned", action="store_true", help="Qwen and its tuned checkpoints instead of the released models")
    a = ap.parse_args()
    t0 = time.time()
    out = a.root / "analysis/ban_calibration"
    allc = sorted(f"{p.parts[-3]}/{p.parts[-2]}" for p in (a.root / "runs/sban").glob("*/*/judged.jsonl.gz"))
    allc = [c for c in allc if (a.root / "runs/py" / c / "judged.jsonl.gz").exists()]
    conds = [c for c in allc if (out / "scores" / f"sban__{c.replace('/', '__')}.jsonl.gz").exists()]
    tuned = ["qwen/base", "qwen/step-001119", "qwen.hwide/step-000528", "qwen.hnarrow/step-000528"]
    conds = [c for c in tuned if c in conds] if a.tuned else [c for c in conds if c.endswith("/base")]
    pairs = [(tuned[2], tuned[3]), (tuned[1], tuned[0]), (tuned[2], tuned[0]), (tuned[3], tuned[0])] if a.tuned else []
    name = "summary_tuned" if a.tuned else "summary"
    temps = [0.5, 0.67, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0]
    with mp.Pool(a.procs) as pool:
        D = {k: v for k, v in pool.imap_unordered(_load, [(a.root, s, c) for s in ("py",) + SUITES for c in allc]) if v}
    print(f"loaded {len(allc)} conditions, {len(conds)} with token confidence ({time.time() - t0:.0f} s)", flush=True)
    J = []
    for s in SUITES:
        J += [(f"change:{s}", dict(s=s, conds=conds, reps=a.boot)), (f"ece:{s}", dict(s=s, conds=conds, reps=a.boot)),
              (f"stuck:{s}", dict(s=s, conds=conds, reps=a.boot)), (f"logit:{s}", dict(s=s, conds=conds, reps=a.boot))]
        J += [(f"predict:{s}:{'solved' if q else 'all'}:{'conf' if cf else 'agree11'}",
               dict(s=s, conds=conds if cf else allc, reps=a.boot, solved=q, conf=cf)) for q in (True, False) for cf in (True, False)]
    J += [(f"excess:{s}:{c}", dict(s=s, conds=conds, reps=a.boot, control=c)) for s in ("sban", "sban-syn") for c in ("ctl-self", "ctl-neutral")]
    if pairs:
        J += [(f"contrast:{s}", dict(s=s, conds=conds, reps=a.boot, pairs=pairs)) for s in SUITES]
    with mp.Pool(a.procs, _init, ({"D": D, "temps": temps, "j1": temps.index(1.0)},)) as pool:
        R = dict(pool.imap_unordered(section, J))
    R["conditions"], R["conditions_agreement"] = conds, allc
    (out / f"{name}.json").write_text(json.dumps(R, indent=1, sort_keys=True), encoding="utf-8", newline="\n")

    L = ["# Piece 4: calibration under a constraint", "",
         f"Token confidence for {len(conds)} conditions: {', '.join(conds)}. Agreement also for all {len(allc)}. "
         "Greedy answers; 95% bootstrap intervals over tasks; * = excludes 0. See the script for definitions.", "",
         "## Confidence and success, without -> with the constraint (same tasks)", "",
         "| suite | condition | confidence | change | greedy success | change |", "|---|---|---|---|---|---|"]
    for s in SUITES:
        for c in conds + ["average"]:
            x = R[f"change:{s}"][c]
            L.append(f"| {s} | {c} | {x['conf_u']['est']:.3f} -> {x['conf_b']['est']:.3f} | {fmt(x['d_conf'], star=True)} | "
                     f"{x['ok_u']['est']:.3f} -> {x['ok_b']['est']:.3f} | {fmt(x['d_ok'], star=True)} |")
    L += ["", "## Beyond the control constraint (ban minus control, shared tasks)", "", "| ban | control | condition | confidence | success |", "|---|---|---|---|---|"]
    for s in ("sban", "sban-syn"):
        for k in ("ctl-self", "ctl-neutral"):
            for c in conds + ["average"]:
                x = R[f"excess:{s}:{k}"][c]
                L.append(f"| {s} | {k} | {c} | {fmt(x['conf'], star=True)} | {fmt(x['ok'], star=True)} |")
    L += ["", "## ECE", "", f"T is fitted per model on half the tasks; the grid runs from {temps[0]} to {temps[-1]}. "
          "For the whole-answer probability (seq) the best T is the lowest on the grid, so its scaled ECE is not a real optimum: do not report it. "
          "Raw seq is close to 0 for almost every answer, so its ECE simply equals the success rate.", "",
          "| suite | confidence | condition | ECE without | ECE with | difference | scaled: without | scaled: with, T from no-ban | scaled: with, own T | T without / with |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for s in SUITES:
        for kind in ("tok", "seq"):
            for c in conds:
                x = R[f"ece:{s}"][kind][c]
                L.append(f"| {s} | {kind} | {c} | {x['raw_u']['est']:.3f} | {x['raw_b']['est']:.3f} | {fmt(x['raw_diff'], star=True)} | {x['ts_u']:.3f} | "
                         f"{x['ts_b_T_from_u']:.3f} | {x['ts_b_T_from_b']:.3f} | {x['T_u']:g} / {x['T_b']:g} |")
            L.append(f"| {s} | {kind} | average | | | {fmt(R[f'ece:{s}'][kind]['average_raw_diff'], star=True)} | | | | |")
    L += ["", "## Confident but stuck", "",
          "High = at or above the model's own upper quartile without a constraint. Lost = solved without the constraint, failed with it; kept = solved both times.", "",
          "| suite | condition | failures with high confidence | same, without constraint | lost (n) | lost with high confidence | kept with high confidence | confidence of lost: without -> with | confidence of kept: without -> with |",
          "|---|---|---|---|---|---|---|---|---|"]
    pc = lambda e: "n/a" if math.isnan(e["est"]) else f"{100 * e['est']:.0f}% [{100 * e['lo']:.0f}, {100 * e['hi']:.0f}]"
    for s in SUITES:
        for c in conds + ["average"]:
            x = R[f"stuck:{s}"][c]
            L.append(f"| {s} | {c} | {pc(x['fail_high_b'])} | {pc(x['fail_high_u'])} | {R[f'stuck:{s}']['n_lost'].get(c, '')} | {pc(x['lost_high_b'])} | {pc(x['kept_high_b'])} | "
                     f"{x['lost_conf_u']['est']:.3f} -> {x['lost_conf_b']['est']:.3f} | {x['kept_conf_u']['est']:.3f} -> {x['kept_conf_b']['est']:.3f} |")
    L += ["", "## What predicts greedy success under the constraint (AUROC, 0.5 = chance)", "",
          "Mean of the within-condition AUROCs. 'solved' = only tasks the model solves without the constraint.", "",
          "| suite | tasks | conditions | pairs (success) | " + " | ".join(names := ["pass rate without", "confidence without", "confidence under", "confidence change", "agreement without", "agreement under", "agreement change"]) + " |",
          "|" + "---|" * (4 + len(names))]
    u = lambda e: f"{e['est']:.3f} [{e['lo']:.3f}, {e['hi']:.3f}]" if e else ""
    for s in SUITES:
        for q in ("solved", "all"):
            for k in ("conf", "agree11"):
                x = R[f"predict:{s}:{q}:{k}"]
                L.append(f"| {s} | {q} | {len(conds) if k == 'conf' else len(allc)} | {x['n_pairs']} ({x['success']:.2f}) | " + " | ".join(u(x.get(m)) for m in names) + " |")
    L += ["", "## Logistic model: success under the constraint (log-odds per SD, model as a fixed effect)", "", "| suite | pairs | pass rate | confidence without | confidence change |", "|---|---|---|---|---|"]
    for s in SUITES:
        x = R[f"logit:{s}"]
        L.append(f"| {s} | {x['n_pairs']} | " + " | ".join(fmt(x[k], star=True) for k in ("pass rate", "confidence without", "confidence change")) + " |")
    if pairs:
        L += ["", "## Contrasts between checkpoints (same tasks)", "",
              "change = with minus without the constraint; beyond = that change minus the one under ctl-self. The last four columns are differences of changes.", "",
              "| suite | contrast | success without | success with | confidence with | change in success | change in confidence | change in ECE (tok) | beyond ctl-self: success; confidence |",
              "|---|---|---|---|---|---|---|---|---|"]
        for s in SUITES:
            for a_, b_ in pairs:
                x = R[f"contrast:{s}"][f"{a_} - {b_}"]
                bey = f"{fmt(x['x_ok'], star=True)}; {fmt(x['x_conf'], star=True)}" if "x_ok" in x else ""
                L.append(f"| {s} | {a_} - {b_} | " + " | ".join(fmt(x[k], star=True) for k in ("ok_u", "ok_b", "conf_b", "d_ok", "d_conf", "d_ece")) + f" | {bey} |")
    (out / f"{name}.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(f"written to {out} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
