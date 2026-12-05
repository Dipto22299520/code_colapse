"""Ban benchmark for two runs, paired over tasks (plan v2 kill check 2: H-narrow vs H-wide).

For each shared-ban suite and control it reports, per run (means over tasks):
  success             solved with the banned feature absent
  violated            used the banned feature
  pass_ignoring_ban   solved, ban or not
  unconstrained_pass  sampled pass@1 on the same tasks with no ban (runs/py)
  retention           success / unconstrained_pass
and B - A paired over tasks, with a 95% bootstrap interval, for:
  success
  cost_vs_self        (ctl-self success - ban success): the ban's cost beyond "any added constraint hurts"
  cost_vs_neutral     (ctl-neutral success - ban success)
  unconstrained_pass
When both runs have runs/py, the diversity metrics are compared too, on the tasks both can be
measured on. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

A run is <model>/<ckpt> (e.g. qwen.hwide/step-000528, qwen/base). Writes
<root>/analysis/regime_bans/<a>__<b>.{json,md} unless --out is given.

  python analysis/regime_bans.py --root <ROOT> --a qwen.hwide/step-000528 --b qwen.hnarrow/step-000528
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from collapse.analyze import paired_bootstrap
from collapse.io import read_jsonl

BANS = ("sban", "sban-syn")
CONTROLS = ("ctl-self", "ctl-neutral", "ctl-prefix")
DIV = ("distinct_approach", "mass_coverage", "rare_recall", "kl_human_model", "distinct_ast")


def per_task(root: Path, suite: str, run: str) -> dict | None:
    p = root / "runs" / suite / run / "per_task.jsonl.gz"
    return {r["task_id"]: r for r in read_jsonl(p)} if p.exists() else None


def _ok(v) -> bool:
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def paired(A: dict, B: dict, f, ids=None) -> dict | None:
    """B - A of f(task row) over tasks where both values exist."""
    ids = sorted(set(A) & set(B)) if ids is None else ids
    pairs = [(f(A[t]), f(B[t])) for t in ids if t in A and t in B]
    pairs = [(a, b) for a, b in pairs if _ok(a) and _ok(b)]
    return paired_bootstrap([a for a, _ in pairs], [b for _, b in pairs]) if pairs else None


def compare(root: Path, a: str, b: str) -> dict:
    out = {"a": a, "b": b, "suites": {}, "py": None}
    free = {r: per_task(root, "py", r) for r in (a, b)}
    for suite in BANS + CONTROLS:
        P = {r: per_task(root, suite, r) for r in (a, b)}
        if not all(P.values()):
            out["suites"][suite] = None
            continue
        res = {"runs": {}, "b_minus_a": {}}
        for r in (a, b):
            rows = P[r].values()
            row = {k: sum(x[k] for x in rows) / len(P[r]) for k in ("success", "violated", "pass_ignoring_ban")}
            row["n_tasks"] = len(P[r])
            F = free[r] or {}
            ids = [t for t in P[r] if t in F]
            if ids:
                row["unconstrained_pass"] = sum(F[t]["pass@1"] for t in ids) / len(ids)
                row["retention"] = row["success"] / row["unconstrained_pass"] if row["unconstrained_pass"] else None
            res["runs"][r] = row
        A, B = P[a], P[b]
        res["b_minus_a"]["success"] = paired(A, B, lambda x: x["success"])
        if suite in BANS:
            for ctl, key in (("ctl-self", "cost_vs_self"), ("ctl-neutral", "cost_vs_neutral")):
                C = {r: per_task(root, ctl, r) for r in (a, b)}
                if all(C.values()):
                    ids = [t for t in sorted(set(A) & set(B)) if t in C[a] and t in C[b]]
                    ca = {t: C[a][t]["success"] - A[t]["success"] for t in ids}
                    cb = {t: C[b][t]["success"] - B[t]["success"] for t in ids}
                    res["b_minus_a"][key] = paired_bootstrap([ca[t] for t in ids], [cb[t] for t in ids]) if ids else None
        if all(free.values()):
            ids = sorted(set(A) & set(B))
            res["b_minus_a"]["unconstrained_pass"] = paired(free[a], free[b], lambda x: x["pass@1"], ids)
        out["suites"][suite] = res
    if all(free.values()):
        Fa, Fb = free[a], free[b]
        py = {"pass@1": paired(Fa, Fb, lambda x: x["pass@1"]),
              "greedy_pass": paired(Fa, Fb, lambda x: x["greedy_pass"] if x["greedy_pass"] is None else float(x["greedy_pass"]))}
        both = [t for t in sorted(set(Fa) & set(Fb)) if Fa[t].get("div") and Fb[t].get("div")]
        for k in DIV:
            py[k] = paired(Fa, Fb, lambda x, k=k: x["div"].get(k), both)
        out["py"] = py
    return out


def _ci(s: dict | None) -> str:
    if not s:
        return "—"
    tag = " *" if s["lo"] > 0 or s["hi"] < 0 else ""
    return f"{s['diff']:+.4f} [{s['lo']:+.4f}, {s['hi']:+.4f}] n={s['n']}{tag}"


def markdown(res: dict) -> str:
    a, b = res["a"], res["b"]
    md = [f"# Ban benchmark: {b} minus {a}", "",
          "Paired over tasks, 95% bootstrap interval; * = interval excludes 0. "
          "Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.", "",
          "| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |",
          "|---|---|---|---|---|---|---|---|"]
    for suite, s in res["suites"].items():
        if not s:
            md.append(f"| {suite} | (missing for one or both runs) | | | | | | |")
            continue
        for r, row in s["runs"].items():
            up, ret = row.get("unconstrained_pass"), row.get("retention")
            md.append(f"| {suite} | {r} | {row['n_tasks']} | {row['success']:.4f} | {row['violated']:.4f} | "
                      f"{row['pass_ignoring_ban']:.4f} | {'—' if up is None else f'{up:.4f}'} | "
                      f"{'—' if ret is None else f'{ret:.3f}'} |")
    md += ["", f"## {b} minus {a}", "", "| suite | statistic | B − A |", "|---|---|---|"]
    for suite, s in res["suites"].items():
        for k, v in (s or {}).get("b_minus_a", {}).items():
            md.append(f"| {suite} | {k} | {_ci(v)} |")
    if res["py"]:
        md += ["", "## Python eval (no ban)", "", "| metric | B − A |", "|---|---|"]
        md += [f"| {k} | {_ci(v)} |" for k, v in res["py"].items()]
    md += ["", "cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control."]
    return "\n".join(md) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--a", required=True, help="reference run <model>/<ckpt>, e.g. qwen.hwide/step-000528")
    ap.add_argument("--b", required=True, help="compared run <model>/<ckpt>, e.g. qwen.hnarrow/step-000528")
    ap.add_argument("--out", type=Path, default=None, help="output stem (default <root>/analysis/regime_bans/<a>__<b>)")
    x = ap.parse_args(argv)
    res = compare(x.root, x.a, x.b)
    if not any(res["suites"].values()) and not res["py"]:
        raise SystemExit(f"no per_task results for both {x.a} and {x.b}")
    stem = x.out or x.root / "analysis" / "regime_bans" / f"{x.a.replace('/', '_')}__{x.b.replace('/', '_')}"
    stem.parent.mkdir(parents=True, exist_ok=True)
    md = markdown(res)
    # names contain dots (qwen.hwide), so append the suffix rather than Path.with_suffix
    (stem.parent / f"{stem.name}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    (stem.parent / f"{stem.name}.md").write_text(md, encoding="utf-8")
    print(md)
    print(f"written to {stem}.md / .json")


if __name__ == "__main__":
    main()
