"""Execute every greedy and sampled completion of a run. CPU only; can run on a CPU runtime.

Writes judged.jsonl.gz: {task_id, greedy_pass, passes: [bool]*n, compliant: [bool]*n | null}.
`compliant` is set for the ban suite: the output must not use the banned feature.
"""
from __future__ import annotations

from pathlib import Path

from . import prompts
from .diversity.features import describe, violates
from .execute import judge_python
from .io import read_jsonl, write_jsonl


def run(tasks: list[dict], run_dir: Path, cfg, bird_root: Path | None = None) -> None:
    out = run_dir / "judged.jsonl.gz"
    by_id = {t["task_id"]: t for t in tasks}
    greedy = {r["task_id"]: r["text"] for r in read_jsonl(run_dir / "greedy.jsonl")}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(run_dir / "samples.jsonl.gz")}
    ids = [i for i in by_id if i in samples]
    if not ids:
        raise SystemExit(f"no samples in {run_dir}")
    if len(ids) < len(by_id):
        print(f"WARNING: {len(by_id) - len(ids)} tasks have no samples yet; judging {len(ids)}")
    prev = {r["task_id"]: len(r["passes"]) for r in read_jsonl(out)}
    if prev and all(prev.get(i) == len(samples[i]) for i in ids):
        print(f"{run_dir}: already judged")
        return

    sql = by_id[ids[0]].get("kind") == "sql"
    flat_t, flat_c = [], []
    for i in ids:
        for text in [greedy.get(i)] + samples[i]:
            flat_t.append(by_id[i])
            if text is None:
                flat_c.append(None)
            else:  # prefix-start tasks run prefix + continuation
                flat_c.append(prompts.extract_sql(text) if sql else prompts.program(by_id[i], text))

    if sql:
        from .data.bird import judge_sql

        res = judge_sql(flat_t, flat_c, bird_root, cfg.exec)
    else:
        res = judge_python(flat_c, [t["tests"] for t in flat_t], cfg.exec, desc=f"exec {run_dir.name}")

    rows, k = [], 0
    for i in ids:
        n = len(samples[i]) + 1
        r, codes = res[k:k + n], flat_c[k:k + n]
        k += n
        ban = by_id[i].get("ban")
        comp = [bool(c) and not violates(set(describe(c)["approach"]), ban["feature"]) for c in codes[1:]] if ban else None
        rows.append({"task_id": i, "greedy_pass": bool(r[0]) if i in greedy else None,
                     "passes": [bool(x) for x in r[1:]], "compliant": comp})
    write_jsonl(out, rows)
    n_ok = sum(sum(r["passes"]) for r in rows)
    n_all = sum(len(r["passes"]) for r in rows)
    g = [r["greedy_pass"] for r in rows if r["greedy_pass"] is not None]
    print(f"{run_dir}: greedy pass@1 {sum(g) / max(1, len(g)):.3f}, sample pass rate {n_ok / n_all:.3f}")
