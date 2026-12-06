"""Strict check of one run folder before it is resumed or judged.

The package's reader stops quietly at the first damaged row, which is right for a file cut off at
its end. But if a machine died in the middle of a write and sampling then resumed, the new rows sit
behind the damaged one and are never read: the run would be judged on fewer tasks than it has. This
script reads greedy.jsonl, samples.jsonl.gz and scores.jsonl.gz to the end and fails on any damage.
It never changes a file.

    python scripts/check_run.py <run folder> [--tasks <tasks .jsonl>]   (--tasks: every task present)
"""
import argparse
import gzip
import json
import sys
from pathlib import Path


def rows(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            try:
                yield json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"row {i} is not JSON ({e})") from None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--tasks")
    a = ap.parse_args()
    run, bad, ids = Path(a.run), [], {}
    for name in ("greedy.jsonl", "samples.jsonl.gz", "scores.jsonl.gz"):
        p = run / name
        if not p.exists():
            continue
        try:
            ids[name] = {r["task_id"] for r in rows(p)}
        except Exception as e:  # EOFError / zlib.error / BadGzipFile / ValueError
            bad.append(f"{p}: damaged ({type(e).__name__}: {e})")
    if a.tasks and not bad:
        want = {json.loads(l)["task_id"] for l in open(a.tasks, encoding="utf-8")}
        for name in ("greedy.jsonl", "samples.jsonl.gz"):
            missing = want - ids.get(name, set())
            if missing:
                bad.append(f"{run / name}: {len(missing)} of {len(want)} tasks missing")
    for b in bad:
        print(b)
    if bad:
        print("Do not resume or judge this run. A damaged file needs a decision from the repo owner "
              "(usually: move the run aside and sample it again).")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
