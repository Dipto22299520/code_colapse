"""Plan v2, piece 1 without new sampling: shared human-derived bans and filtered pass@k.

For every eval task, pick one shared ban per tier from the accepted human solutions. Then, in
the existing unconstrained samples of each run, count the correct programs that already avoid
the banned feature ("filtered pass@k"). This measures whether another route exists in the
model's distribution at all, independently of instruction following.

Ban rule (per task, per tier):
  candidates = features in BANS of that tier, used by >= 30 % of human solutions and avoided
               by >= 20 % of them (so the task is provably solvable without it);
  ban        = the candidate used by the most humans (ties: alphabetical).
Tiers: "approach" (sorting, recursion, data structures, modules, built-in and method calls) is
the main result; "syntax" (loop forms, comprehensions, lambda, slicing, nesting) is reported
separately, because swapping one syntax form for another is a rewrite, not a new approach.

Compliance reuses the package's own approach extractor and `violates` (same as the v1 ban
judge). Read-only on tasks/ and runs/; writes only to <root>/analysis/shared_ban/.

Usage (normal user, package installed):
  python analysis/shared_ban.py --root <COLLAPSE_ROOT> --runs qwen/base,qwen/step-001119
The first run is the reference; every other run is compared with it, paired by task.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from collapse.analyze import paired_bootstrap
from collapse.calibration import pass_at_k
from collapse.diversity.features import BANS, describe, violates
from collapse.io import read_jsonl, write_jsonl

MIN_USE, MIN_AVOID = 0.30, 0.20
KS = (1, 10, 100)

# Tier of every bannable feature. Edit here and re-run to change the split.
SYNTAX = {"c:for", "c:while", "c:comprehension", "c:lambda", "c:slice_step", "c:nested_loop"}
# Judgment calls, reported in the summary: c:dict / c:set -> approach (data-structure choice);
# b:enumerate / b:zip -> approach (built-in calls) though arguably rewrites;
# c:slice_step / c:nested_loop -> syntax (mechanical rewrites).
JUDGMENT_CALLS = {"c:dict": "approach", "c:set": "approach", "b:enumerate": "approach",
                  "b:zip": "approach", "c:slice_step": "syntax", "c:nested_loop": "syntax"}
# b:any and b:all are one ban ("Do not use any() or all()"); violates() covers both.
TIER = {f: ("syntax" if f in SYNTAX else "approach") for f in BANS if f != "b:all"}
TIERS = ("approach", "syntax")


# --------------------------------------------------------------------------- bans

def _human_task(item):
    task_id, codes = item
    appr = [set(describe(c)["approach"]) for c in codes]
    n = len(appr)
    return task_id, n, {f: sum(violates(a, f) for a in appr) / n for f in TIER}


def pick(share: dict[str, float]) -> dict:
    out = {}
    for tier in TIERS:
        cands = [(f, s) for f, s in share.items() if TIER[f] == tier and s >= MIN_USE and 1 - s >= MIN_AVOID]
        if cands:
            f, s = min(cands, key=lambda x: (-x[1], x[0]))
            out[tier] = {"feature": f, "human_use": round(s, 4), "human_avoid": round(1 - s, 4),
                         "phrase": BANS[f], "n_candidates": len(cands)}
        else:
            out[tier] = None
    return out


def build_bans(root: Path, pool) -> dict[str, dict]:
    items = [(r["task_id"], [s["code"] for s in r["solutions"]]) for r in read_jsonl(root / "tasks" / "humans.jsonl.gz")]
    bans = {}
    for task_id, n, share in pool.imap_unordered(_human_task, items, chunksize=4):
        bans[task_id] = {"task_id": task_id, "n_human": n} | pick(share) | {
            "human_use": {f: round(s, 4) for f, s in sorted(share.items()) if s > 0}}
    return bans


# --------------------------------------------------------------------------- runs

def _run_task(item):
    from collapse.prompts import extract_code

    task_id, texts, passes, greedy_pass, bans = item
    idx = [i for i, ok in enumerate(passes) if ok]
    appr = {i: set(describe(extract_code(texts[i]) or "")["approach"]) for i in idx}
    row = {"task_id": task_id, "n": len(passes), "c": len(idx),
           "c_A": sum(i % 2 == 0 for i in idx), "c_B": sum(i % 2 == 1 for i in idx),
           "greedy_pass": greedy_pass}
    for tier in TIERS:
        b = bans.get(tier)
        if not b:
            continue
        avoid = [i for i in idx if not violates(appr[i], b["feature"])]
        row[tier] = {"feature": b["feature"], "c_avoid": len(avoid),
                     "c_avoid_A": sum(i % 2 == 0 for i in avoid), "c_avoid_B": sum(i % 2 == 1 for i in avoid)}
    return row


def score_run(root: Path, run: str, bans: dict, pool) -> list[dict]:
    d = root / "runs" / "py" / run
    judged = {r["task_id"]: r for r in read_jsonl(d / "judged.jsonl.gz")}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(d / "samples.jsonl.gz")}
    items = []
    for t, j in judged.items():
        if t not in bans:
            continue
        assert len(samples[t]) == len(j["passes"]), (run, t)
        items.append((t, samples[t], j["passes"], j["greedy_pass"], bans[t]))
    return sorted(pool.imap_unordered(_run_task, items, chunksize=4), key=lambda r: r["task_id"])


# --------------------------------------------------------------------------- summary

def _m(xs):
    return float(np.mean(xs)) if len(xs) else float("nan")


def summarize(rows: dict[str, list[dict]], runs: list[str]) -> dict:
    per = {r: {x["task_id"]: x for x in rows[r]} for r in runs}
    ref = runs[0]
    out = {}
    for tier in TIERS:
        tids = sorted(t for t in per[ref] if tier in per[ref][t] and all(t in per[r] for r in runs))
        solved_all = [t for t in tids if all(per[r][t]["c"] > 0 for r in runs)]

        def series(r, ids=tids):
            P = per[r]
            s = {"sampled_pass@1": [P[t]["c"] / P[t]["n"] for t in ids],
                 "greedy_pass@1": [float(bool(P[t]["greedy_pass"])) for t in ids]}
            for k in KS:
                s[f"filtered_pass@{k}"] = [pass_at_k(P[t]["n"], P[t][tier]["c_avoid"], k) for t in ids]
            s["route_exists"] = [float(P[t][tier]["c_avoid"] > 0) for t in ids]
            return s

        def retention(r):
            return [per[r][t][tier]["c_avoid"] / per[r][t]["c"] for t in solved_all]

        S = {r: series(r) for r in runs}
        tier_out = {"n_tasks": len(tids), "n_solved_by_all": len(solved_all),
                    "ban_mix": dict(Counter(per[ref][t][tier]["feature"] for t in tids).most_common()),
                    "runs": {}, "vs_ref": {}, "by_feature": {}}
        for r in runs:
            tier_out["runs"][r] = {k: _m(v) for k, v in S[r].items()} | {"retention_share": _m(retention(r))}
        for r in runs[1:]:
            tier_out["vs_ref"][r] = {k: paired_bootstrap(S[ref][k], S[r][k]) for k in S[r]} | {
                "retention_share": paired_bootstrap(retention(ref), retention(r)) if solved_all else None}
        groups = defaultdict(list)
        for t in tids:
            groups[per[ref][t][tier]["feature"]].append(t)
        for f, ids in sorted(groups.items(), key=lambda x: -len(x[1])):
            fs = {"n_tasks": len(ids)}
            for r in runs:
                s = series(r, ids)
                solved = [t for t in ids if all(per[q][t]["c"] > 0 for q in runs)]
                fs[r] = {"sampled_pass@1": _m(s["sampled_pass@1"]), "filtered_pass@1": _m(s["filtered_pass@1"]),
                         "filtered_pass@10": _m(s["filtered_pass@10"]),
                         "retention_share": _m([per[r][t][tier]["c_avoid"] / per[r][t]["c"] for t in solved]),
                         "n_solved_by_all": len(solved)}
            tier_out["by_feature"][f] = fs
        out[tier] = tier_out
    return out


def _ci(b):
    return f"{b['diff']:+.4f} [{b['lo']:+.4f}, {b['hi']:+.4f}]" if b else "n/a"


def to_markdown(summary: dict, bans: dict, runs: list[str], meta: dict) -> str:
    ref = runs[0]
    L = ["# Shared bans and filtered pass@k (no new sampling)", "",
         f"Runs: {', '.join(runs)} (reference: {ref}). Samples per task: 256 unconstrained (T = 1.0).",
         f"Ban rule: feature in BANS, used by >= {MIN_USE:.0%} and avoided by >= {MIN_AVOID:.0%} of human "
         "solutions; most-used candidate per tier.",
         "Filtered pass@k = pass@k counting only correct programs that do not use the banned feature.",
         "Retention = share of a task's correct programs that avoid the feature (tasks solved by every run).", "",
         "Tier judgment calls: " + ", ".join(f"{f} -> {t}" for f, t in JUDGMENT_CALLS.items()) + ".", ""]
    n_tasks = len(bans)
    for tier in TIERS:
        s = summary[tier]
        no_ban = sum(1 for b in bans.values() if not b.get(tier))
        L += [f"## Tier: {tier}", "",
              f"Tasks with a {tier} ban: {s['n_tasks']} of {n_tasks} ({no_ban} have no eligible feature). "
              f"Solved unconstrained by every run: {s['n_solved_by_all']}.", ""]
        keys = ["sampled_pass@1", "greedy_pass@1", "filtered_pass@1", "filtered_pass@10", "filtered_pass@100",
                "route_exists", "retention_share"]
        L += ["| metric | " + " | ".join(runs) + " | " + " | ".join(f"{r} − {ref} (95% CI)" for r in runs[1:]) + " |",
              "|---" * (1 + len(runs) + len(runs) - 1) + "|"]
        for k in keys:
            vals = " | ".join(f"{s['runs'][r][k]:.4f}" for r in runs)
            diffs = " | ".join(_ci(s["vs_ref"][r].get(k)) for r in runs[1:])
            L.append(f"| {k} | {vals} | {diffs} |")
        L += ["", "Ban mix: " + ", ".join(f"{f} {n}" for f, n in s["ban_mix"].items()), "",
              "| banned feature | tasks | " + " | ".join(f"{r} filtered@1 | {r} retention" for r in runs) + " |",
              "|---|---" + "|---|---" * len(runs) + "|"]
        for f, fs in s["by_feature"].items():
            cells = " | ".join(f"{fs[r]['filtered_pass@1']:.4f} | {fs[r]['retention_share']:.3f}" for r in runs)
            L.append(f"| {f} | {fs['n_tasks']} | {cells} |")
        L.append("")
    L += [f"_Generated {meta['generated']} in {meta['seconds']:.0f} s._", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path, help="the COLLAPSE_ROOT folder (has tasks/ and runs/)")
    ap.add_argument("--runs", required=True, help="comma list of <model>/<ckpt>; the first is the reference")
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    runs = a.runs.split(",")
    out = a.root / "analysis" / "shared_ban"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with mp.get_context("fork").Pool(a.procs) as pool:
        bans = build_bans(a.root, pool)
        write_jsonl(out / "bans.jsonl", [bans[t] for t in sorted(bans)])
        print(f"bans for {len(bans)} tasks ({time.time() - t0:.0f} s)", flush=True)
        rows = {}
        for r in runs:
            rows[r] = score_run(a.root, r, bans, pool)
            write_jsonl(out / f"per_task_{r.replace('/', '_')}.jsonl.gz", rows[r])
            print(f"{r}: {len(rows[r])} tasks ({time.time() - t0:.0f} s)", flush=True)
    summary = summarize(rows, runs)
    meta = {"generated": time.strftime("%Y-%m-%d %H:%M"), "seconds": time.time() - t0, "runs": runs,
            "min_use": MIN_USE, "min_avoid": MIN_AVOID, "tiers": TIER, "judgment_calls": JUDGMENT_CALLS}
    (out / "summary.json").write_text(json.dumps({"meta": meta, "summary": summary}, indent=1), encoding="utf-8")
    md = to_markdown(summary, bans, runs, meta)
    (out / "summary.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
