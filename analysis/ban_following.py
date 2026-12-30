"""How much does "Do not use X" change what a model writes? One table for every released model and wording.

For each model, on the 263 problems of the approach-ban benchmark:
  uses          share of answers that use the banned feature (or hold no program), without the ban in
                the prompt and with it. Same rule as the judge: `compliant` in judged.jsonl.gz.
  cut           1 - uses_with / uses_without (ratio of the two means over problems)
  correct+free  share of answers that pass all tests and do not use the feature, without and with the ban
  correct       share that pass all tests, the ban ignored
Intervals: 95% bootstrap over problems (the same resamples for every row, so rows can be compared).
The size comparison within a family is the difference between two models' cuts, on the same resamples.

The no-ban run of a model is `py/<model>/base` (256 samples) for the two 1.5B-class models and
`free/<model>/base` (128 samples) for the others; the prompt is the same. Ban runs have 64 samples.

Model-written programs are only parsed here (ast). Nothing is executed.

Usage:  python analysis/ban_following.py --root results
Writes <root>/analysis/ban_following/{summary.json, summary.md}.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from collapse import prompts  # noqa: E402
from collapse.diversity.features import describe, violates  # noqa: E402
from collapse.io import read_jsonl  # noqa: E402

MODELS = {  # key -> (label, family, size, no-ban run)
    "qwen": ("Qwen 1.5B", "qwen", 1.5, "py/qwen/base"),
    "qwen3b": ("Qwen 3B", "qwen", 3.0, "free/qwen3b/base"),
    "qwen7b": ("Qwen 7B", "qwen", 7.0, "free/qwen7b/base"),
    "deepseek": ("DeepSeek 1.3B", "deepseek", 1.3, "py/deepseek/base"),
    "deepseek7b": ("DeepSeek 6.7B", "deepseek", 6.7, "free/deepseek7b/base"),
}
WORDINGS = {"sban": "after the instructions", "sban-strong": "hard requirement", "sban-end": "after the statement",
            "sban-sys": "system message"}
SIZE_PAIRS = [("qwen", "qwen3b"), ("qwen", "qwen7b"), ("qwen3b", "qwen7b"), ("deepseek", "deepseek7b")]
BINDS = 0.5
REPS, SEED = 4000, 0
_TASKS: dict = {}


def _uses(a):
    tid, text = a
    t = _TASKS[tid]
    c = prompts.program(t, text)
    return not (bool(c) and not violates(set(describe(c)["approach"]), t["ban"]["feature"]))


def no_ban(root: Path, run: str, ids: list[str], pool) -> dict:
    """Per problem: share that uses the feature, is correct and free of it, is correct."""
    d = root / "runs" / run
    texts = {r["task_id"]: r["texts"] for r in read_jsonl(d / "samples.jsonl.gz")}
    passes = {r["task_id"]: r["passes"] for r in read_jsonl(d / "judged.jsonl.gz")}
    flat = [(i, x) for i in ids for x in texts[i]]
    u = pool.map(_uses, flat, chunksize=500)
    out, k = {"use": [], "ok": [], "pass": []}, 0
    for i in ids:
        n = len(texts[i])
        uu, p = np.array(u[k:k + n]), np.array(passes[i], bool)
        k += n
        assert len(p) == n
        out["use"].append(uu.mean()), out["ok"].append((p & ~uu).mean()), out["pass"].append(p.mean())
    return {k: np.array(v) for k, v in out.items()} | {"n": len(texts[ids[0]])}


def with_ban(root: Path, run: str, ids: list[str]) -> dict | None:
    f = root / "runs" / run / "judged.jsonl.gz"
    if not f.exists():
        return None
    j = {r["task_id"]: r for r in read_jsonl(f)}
    c = [np.array(j[i]["compliant"], bool) for i in ids]
    p = [np.array(j[i]["passes"], bool) for i in ids]
    return {"use": np.array([1 - x.mean() for x in c]), "ok": np.array([(a & b).mean() for a, b in zip(p, c)]),
            "pass": np.array([x.mean() for x in p]), "n": len(c[0])}


def stat(f, B) -> dict:
    """f(index array) -> number; estimate on all problems and a 95% interval over the resamples."""
    b = np.array([f(ix) for ix in B])
    return {"est": float(f(np.arange(B.shape[1]))), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975))}


def fmt(d, signed=False, pct=False):
    s = "+" if signed else ""
    if pct:
        return f"{d['est']:{s}.1%} [{d['lo']:{s}.1%}, {d['hi']:{s}.1%}]"
    return f"{d['est']:{s}.3f} [{d['lo']:{s}.3f}, {d['hi']:{s}.3f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    root = Path(a.root)
    _TASKS.update({t["task_id"]: t for t in read_jsonl(root / "tasks" / "sban.jsonl")})
    ids = sorted(_TASKS)
    B = np.random.default_rng(SEED).integers(0, len(ids), (REPS, len(ids)))
    with mp.Pool(a.procs) as pool:
        free = {m: no_ban(root, v[3], ids, pool) for m, v in MODELS.items()}
    rows, cuts, gains = [], {}, {}
    for m, (label, fam, size, _) in MODELS.items():
        F = free[m]
        for suite, where in WORDINGS.items():
            W = with_ban(root, f"{suite}/{m}/base", ids)
            if W is None:
                continue
            cut = lambda ix, F=F, W=W: 1 - W["use"][ix].mean() / F["use"][ix].mean()  # noqa: E731
            hi = F["use"] >= BINDS
            r = {"model": m, "label": label, "family": fam, "size": size, "suite": suite, "wording": where,
                 "n_free": F["n"], "n_ban": W["n"], "n_tasks": len(ids),
                 "use_free": float(F["use"].mean()), "use_ban": float(W["use"].mean()),
                 "d_use": stat(lambda ix: (W["use"] - F["use"])[ix].mean(), B), "cut": stat(cut, B),
                 "ok_free": float(F["ok"].mean()), "ok_ban": float(W["ok"].mean()),
                 "d_ok": stat(lambda ix: (W["ok"] - F["ok"])[ix].mean(), B),
                 "pass_free": float(F["pass"].mean()), "pass_ban": float(W["pass"].mean()),
                 "d_pass": stat(lambda ix: (W["pass"] - F["pass"])[ix].mean(), B),
                 "binds": {"n": int(hi.sum()), "use_free": float(F["use"][hi].mean()), "use_ban": float(W["use"][hi].mean()),
                           "ok_free": float(F["ok"][hi].mean()), "ok_ban": float(W["ok"][hi].mean())}}
            rows.append(r)
            cuts[(m, suite)] = cut
            gains[(m, suite)] = W["ok"] - F["ok"]
    sizes = []
    for small, big in SIZE_PAIRS:
        if (small, "sban") in cuts and (big, "sban") in cuts:
            f, g = cuts[(small, "sban")], cuts[(big, "sban")]
            d = gains[(big, "sban")] - gains[(small, "sban")]
            sizes.append({"small": MODELS[small][0], "big": MODELS[big][0], "cut_big_minus_small": stat(lambda ix: g(ix) - f(ix), B),
                          "gain_big_minus_small": stat(lambda ix: d[ix].mean(), B)})
    out = root / "analysis" / "ban_following"
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps({"rows": rows, "sizes": sizes}, indent=1))
    L = ["# How much does \"Do not use X\" change what a model writes?", "",
         f"{len(ids)} problems. Intervals are 95% bootstrap intervals over problems. \"Uses\" counts answers that use the "
         "banned feature or hold no program.", "",
         "| Model | Wording | Uses: no ban -> ban | Change | Cut | Correct and ban-free: no ban -> ban | Change | Correct: no ban -> ban | Change |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['label']} | {r['wording']} | {r['use_free']:.3f} -> {r['use_ban']:.3f} | {fmt(r['d_use'], True)} | {fmt(r['cut'], pct=True)} | "
                 f"{r['ok_free']:.3f} -> {r['ok_ban']:.3f} | {fmt(r['d_ok'], True)} | {r['pass_free']:.3f} -> {r['pass_ban']:.3f} | {fmt(r['d_pass'], True)} |")
    L += ["", "## Bigger against smaller model of the same family (original wording)", "",
          "| Smaller | Bigger | Cut of the bigger minus cut of the smaller | Gain in correct and ban-free, bigger minus smaller |", "|---|---|---|---|"]
    L += [f"| {s['small']} | {s['big']} | {fmt(s['cut_big_minus_small'], True, True)} | {fmt(s['gain_big_minus_small'], True)} |" for s in sizes]
    L += ["", f"## Problems where the model uses the feature in at least {BINDS:.0%} of its answers without a ban", "",
          "| Model | Wording | Problems | Uses: no ban -> ban | Correct and ban-free: no ban -> ban |", "|---|---|---|---|---|"]
    for r in rows:
        b = r["binds"]
        L.append(f"| {r['label']} | {r['wording']} | {b['n']} | {b['use_free']:.3f} -> {b['use_ban']:.3f} | {b['ok_free']:.3f} -> {b['ok_ban']:.3f} |")
    (out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
