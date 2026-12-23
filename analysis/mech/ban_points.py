"""Decision points: where a model, asked without any ban, is about to write the banned feature.

For every approach-ban problem we take programs the model wrote with NO ban that use the feature,
and record the character where the feature first appears. analysis/mech/ban_layers.py then replays
the same program up to that point under different prompts, so the only thing that changes is what
the prompt says. Choosing programs from the no-ban run keeps the choice independent of the ban.

CPU only; programs are parsed, never run.

  python -m analysis.mech.ban_points --root results --run results/runs/py/qwen/base --name qwen
"""
from __future__ import annotations

import argparse
import ast
import random
from collections import Counter
from pathlib import Path

from collapse import prompts
from collapse.diversity.features import describe, violates
from collapse.io import read_jsonl, write_jsonl

NAMES = {"c:sort": {"sorted"}, "c:maxmin": {"max", "min"}, "c:set": {"set", "frozenset"},
         "c:dict": {"dict", "Counter", "defaultdict", "OrderedDict"},
         **{f"b:{x}": {x} for x in ("sum", "enumerate", "zip", "abs", "pow")}}
METHODS = {"c:sort": "sort", **{f"a:{x}": x for x in ("count", "join", "replace", "index", "find")}}
NODES = {"c:dict": (ast.Dict, ast.DictComp), "c:set": (ast.Set, ast.SetComp)}
SPECIAL_ALLOW = {"c:sort": "You may sort: sorted() and .sort() are allowed.",
                 "c:dict": "You may use dictionaries (dict, Counter or defaultdict)."}


def allow_phrase(feature: str, ban: str) -> str:
    """The same sentence as a permission: it names the feature but forbids nothing."""
    if feature in SPECIAL_ALLOW:
        return SPECIAL_ALLOW[feature]
    if not ban.startswith("Do not "):
        raise ValueError(ban)
    return "You may " + ban[len("Do not "):]


def first_use(code: str, feature: str) -> int | None:
    """Character offset in `code` of the first token that brings in the feature, or None when it
    cannot be placed (recursion) or when the program reuses the name as a variable."""
    tree = ast.parse(code)
    lines = code.split("\n")
    start = [0]
    for ln in lines:
        start.append(start[-1] + len(ln) + 1)

    def at(line, col):  # ast columns count UTF-8 bytes
        return start[line - 1] + len(lines[line - 1].encode()[:col].decode(errors="ignore"))

    names, hits = NAMES.get(feature, set()), []
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id in names:
            if not isinstance(n.ctx, ast.Load):
                return None
            hits.append(at(n.lineno, n.col_offset))
        elif isinstance(n, ast.Attribute) and (n.attr == METHODS.get(feature) or n.attr in names):
            hits.append(at(n.end_lineno, n.end_col_offset) - len(n.attr))
        elif isinstance(n, NODES.get(feature, ())):
            hits.append(at(n.lineno, n.col_offset))
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            here = at(n.lineno, n.col_offset)
            text = code[here:at(n.end_lineno, n.end_col_offset)]
            if feature.startswith("m:"):
                mod = feature[2:]
                got = [n.module or ""] if isinstance(n, ast.ImportFrom) else [a.name for a in n.names]
                if any(g.split(".")[0] == mod for g in got):
                    hits.append(here + text.index(mod))
            for a in n.names:
                if a.name in names:
                    hits.append(at(a.lineno, a.col_offset))
    return min(hits) if hits else None


def build(root: Path, run: Path, per_problem: int = 2, seed: int = 0) -> list[dict]:
    rng = random.Random(seed)
    statement = {t["task_id"]: t["statement"] for t in read_jsonl(root / "tasks/eval.jsonl")}
    other = {t["task_id"]: t["ban"]["phrase"] for t in read_jsonl(root / "tasks/ctl-self.jsonl")}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(run / "samples.jsonl.gz")}
    passes = {r["task_id"]: r["passes"] for r in read_jsonl(run / "judged.jsonl.gz")}
    out = []
    for t in read_jsonl(root / "tasks/sban.jsonl"):
        p, f = t["task_id"], t["ban"]["feature"]
        if p not in samples or p not in other:
            continue
        cand, seen, n_use, n_ok = [], set(), 0, 0
        for text, ok in zip(samples[p], passes[p]):
            code = prompts.extract_code(text)
            if not code:
                continue
            try:
                ast.parse(code)
            except (SyntaxError, ValueError, RecursionError, MemoryError):
                continue
            n_ok += 1
            if not violates(set(describe(code)["approach"]), f):
                continue
            n_use += 1
            i, base = first_use(code, f), text.find(code)
            if i is None or base < 0 or text[:base + i] in seen or not text.startswith("```"):
                continue
            seen.add(text[:base + i])
            cand.append({"text": text, "char": base + i, "passes": bool(ok)})
        rng.shuffle(cand)
        for c in cand[:per_problem]:
            out.append({"task_id": p, "feature": f, "use_share": round(n_use / max(1, n_ok), 4),
                        "statement": statement[p], "ban": t["ban"]["phrase"], "other": other[p],
                        "allow": allow_phrase(f, t["ban"]["phrase"])} | c)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results")
    ap.add_argument("--run", required=True, help="a run WITHOUT a ban: samples.jsonl.gz and judged.jsonl.gz")
    ap.add_argument("--name", required=True)
    ap.add_argument("--per-problem", type=int, default=2)
    a = ap.parse_args()
    root = Path(a.root)
    rows = build(root, Path(a.run), a.per_problem)
    out = root / "analysis/mech/ban_layers" / f"points_{a.name}.jsonl"
    write_jsonl(out, rows)
    print(f"{out}: {len(rows)} points on {len({r['task_id'] for r in rows})} problems, "
          f"{sum(r['passes'] for r in rows)} from correct programs")
    print(Counter(r["feature"] for r in rows).most_common())


if __name__ == "__main__":
    main()
