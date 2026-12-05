"""Per-task labels for the probes, from the existing judged samples (CPU).

For two runs of the same task set, a reference model "A" (the pilot: pretrained) and a probed
model "B" (the pilot: instruct), each task gets:

  clusters_a / clusters_b   how many correct samples fall in each human approach cluster
                            (cluster ids are per task; -1 = matches no human cluster)
  share_a / share_b         share of correct samples that use each approach-tier bannable feature

and binary targets (null = not used for that target):

  a_only:<f>    B never uses f on this task (share 0); 1 if A uses f in >= min_share of its correct
                samples, 0 if A never does. "Does B's activation predict an approach only A uses?"
  a_use:<f>     A uses f (>= min_share) vs never; reference target, any B behaviour
  b_use:<f>     B uses f vs never; sanity target (B's own behaviour should be easy to read)
  a_only_any    pooled over features: 1 if A uses some feature (>= min_share) that B never uses;
                0 if every feature A uses at all also appears in B's correct samples
  a_only_cluster  the same rule on human approach clusters: 1 if A puts >= min_share of its
                correct samples in a human cluster B never reaches; 0 if every human cluster A
                reaches, B reaches too

Every target needs at least min_correct correct samples from both models on the task. "Never"
is over all of B's correct samples, so a B with more correct samples is harder to label 1:
the bias is against finding A-only approaches.

  python -m analysis.mech.labels --root <COLLAPSE_ROOT> --a qwen-pt/base --b qwen/base
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from collapse import config, prompts
from collapse.analyze import human_spaces
from collapse.diversity.features import BANS, ban_tier, describe, violates
from collapse.io import read_jsonl, write_jsonl

from .common import SEED, log_run

APPROACH = [f for f in BANS if f != "b:all" and ban_tier(f) == "approach"]  # any/all are one ban


def correct_approaches(tasks: dict, run_dir: Path) -> dict[str, list[frozenset]]:
    judged = {r["task_id"]: r for r in read_jsonl(run_dir / "judged.jsonl.gz")}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(run_dir / "samples.jsonl.gz")}
    if not judged:
        raise SystemExit(f"no judged samples in {run_dir}")
    out = {}
    for tid, j in judged.items():
        if tid in tasks and tid in samples:
            out[tid] = [frozenset(describe(prompts.program(tasks[tid], x) or "")["approach"])
                        for x, ok in zip(samples[tid], j["passes"]) if ok]
    return out


def _binary(share: float, min_share: float):
    return 1 if share >= min_share else 0 if share == 0 else None


def _only(share_a: dict, share_b: dict, min_share: float):
    """1: some key A uses >= min_share is absent in B. 0: everything A uses at all, B uses. Else None."""
    if any(v >= min_share and not share_b.get(k) for k, v in share_a.items()):
        return 1
    if all(share_b.get(k) for k, v in share_a.items() if v > 0):
        return 0
    return None


def build(tasks: dict, A: dict, B: dict, hs: dict, *, min_correct: int = 5, min_share: float = 0.1) -> list[dict]:
    rows = []
    for tid in sorted(set(A) & set(B) & set(tasks)):
        a, b = A[tid], B[tid]
        row = {"task_id": tid, "n_correct_a": len(a), "n_correct_b": len(b), "targets": {}}
        h = hs.get(tid)
        if h:
            row["clusters_a"] = dict(Counter(h.assign(x) for x in a))
            row["clusters_b"] = dict(Counter(h.assign(x) for x in b))
        if len(a) < min_correct or len(b) < min_correct:
            rows.append(row)
            continue
        sa = {f: sum(violates(x, f) for x in a) / len(a) for f in APPROACH}
        sb = {f: sum(violates(x, f) for x in b) / len(b) for f in APPROACH}
        row["share_a"] = {f: round(v, 4) for f, v in sa.items() if v}
        row["share_b"] = {f: round(v, 4) for f, v in sb.items() if v}
        T = row["targets"]
        for f in APPROACH:
            T[f"a_use:{f}"] = _binary(sa[f], min_share)
            T[f"b_use:{f}"] = _binary(sb[f], min_share)
            T[f"a_only:{f}"] = _binary(sa[f], min_share) if sb[f] == 0 else None
        T["a_only_any"] = _only(sa, sb, min_share)
        if h:
            ca = {k: v / len(a) for k, v in row["clusters_a"].items() if k != -1}
            cb = {k: v / len(b) for k, v in row["clusters_b"].items() if k != -1}
            T["a_only_cluster"] = _only(ca, cb, min_share)
        rows.append(row)
    return rows


def counts(rows: list[dict]) -> dict[str, tuple[int, int]]:
    c: dict[str, list[int]] = {}
    for r in rows:
        for k, v in r["targets"].items():
            if v is not None:
                c.setdefault(k, [0, 0])[v] += 1
    return {k: (n0, n1) for k, (n0, n1) in sorted(c.items())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--a", required=True, help="reference run <model>/<ckpt> under runs/py (pilot: qwen-pt/base)")
    ap.add_argument("--b", required=True, help="probed run <model>/<ckpt> under runs/py (pilot: qwen/base)")
    ap.add_argument("--tasks", default="eval.jsonl")
    ap.add_argument("--out", type=Path, default=None, help="default <root>/analysis/mech/labels_<a>__<b>.jsonl")
    ap.add_argument("--config", default=None)
    ap.add_argument("--min-correct", type=int, default=5)
    ap.add_argument("--min-share", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)
    cfg = config.load(a.config)
    tasks = {t["task_id"]: t for t in read_jsonl(a.root / "tasks" / a.tasks)}
    A = correct_approaches(tasks, a.root / "runs" / "py" / a.a)
    B = correct_approaches(tasks, a.root / "runs" / "py" / a.b)
    hs = human_spaces(a.root / "tasks" / "humans.jsonl.gz", cfg)
    rows = build(tasks, A, B, hs, min_correct=a.min_correct, min_share=a.min_share)
    out = a.out or a.root / "analysis" / "mech" / f"labels_{a.a.replace('/', '_')}__{a.b.replace('/', '_')}.jsonl"
    write_jsonl(out, rows)
    c = counts(rows)
    log_run(out.parent, "labels", seed=a.seed, layers=None, token_position=None, a=a.a, b=a.b, out=str(out),
            min_correct=a.min_correct, min_share=a.min_share, n_tasks=len(rows))
    print(f"{out}: {len(rows)} tasks")
    print("target: (negatives, positives)")
    for k, v in c.items():
        if min(v) >= 10:
            print(f"  {k}: {v}")
    print(f"  ({sum(1 for v in c.values() if min(v) < 10)} more targets with < 10 in a class)")


if __name__ == "__main__":
    main()
