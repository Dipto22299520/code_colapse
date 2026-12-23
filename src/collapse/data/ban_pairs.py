"""Training data that teaches a model to follow "do not use X", from human solutions only.

For a problem where some human solutions use a feature and others avoid it, one pair is
    problem, no ban            -> a solution that uses the feature
    problem + ban on feature   -> a solution that avoids it
Three files are written. They hold the same problems and the same solutions in the same order;
only the ban sentence of the second row of each pair differs:
    sft_banpair.jsonl    the real ban: other solutions of this problem break it
    sft_bantriv.jsonl    a ban on a feature that none of this problem's solutions use. The ban
                         sentences are the same multiset as in banpair, dealt to other problems
    sft_banplain.jsonl   no ban sentence
Features in cfg.ban_pairs.held_out are never banned in any file, so test bans on them are unseen.
Problems that nearly copy a test problem are dropped. Source: tasks/sft_train.jsonl.
"""
from __future__ import annotations

import ast
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from .. import prompts
from ..diversity.features import BANS, describe, violates
from ..io import read_jsonl, write_jsonl

# Names whose mere mention (map(max, x), key=abs) breaks a ban although no call is parsed.
_NAMES = {"c:sort": {"sorted"}, "c:maxmin": {"max", "min"}, "c:set": {"set", "frozenset"},
          "c:dict": {"dict", "Counter", "defaultdict", "OrderedDict"}, "b:any": {"any", "all"},
          **{f"b:{x}": {x} for x in ("sum", "enumerate", "zip", "abs", "pow")}}


def used_features(code: str, feats: list[str]) -> set[str]:
    """Bannable features of a program. Stricter than `violates`: a banned name also counts when it
    is mentioned without a call. The code must parse."""
    ids = {n.id for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Name)}
    approach = set(describe(code)["approach"])
    return {f for f in feats if violates(approach, f) or ids & _NAMES.get(f, set())}


def _shingles(text: str, k: int = 5) -> set[tuple]:
    text = re.sub(r"^Score[^\n]*\n", "", text.strip()).split("Constraints")[0]
    w = re.findall(r"\w+", text.lower())
    return {tuple(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}


def near_copies(train: dict[str, str], test: dict[str, str], threshold: float) -> set[str]:
    """Training problems whose statement overlaps a test statement (Jaccard of 5-word pieces)."""
    T = {t: _shingles(s) for t, s in test.items()}
    where = defaultdict(set)
    for t, s in T.items():
        for g in s:
            where[g].add(t)
    out = set()
    for p, text in train.items():
        s = _shingles(text)
        for t, n in Counter(t for g in s for t in where.get(g, ())).items():
            if n / len(s | T[t]) >= threshold:
                out.add(p)
    return out


def deal(allowed: list[set[str]], stock: Counter) -> list[str | None]:
    """Give each row one feature from its allowed set, using each feature at most stock[f] times.
    Augmenting paths, so the number of rows served is the largest possible."""
    got: list[str | None] = [None] * len(allowed)
    holders = defaultdict(set)

    def give(i, seen):
        for f in sorted(allowed[i], key=lambda f: (len(holders[f]) - stock[f], f)):
            if f in seen or not stock[f]:
                continue
            seen.add(f)
            if len(holders[f]) < stock[f] or any(give(j, seen) for j in sorted(holders[f])):
                if got[i]:
                    holders[got[i]].discard(i)
                got[i] = f
                holders[f].add(i)
                return True
        return False

    for i in range(len(allowed)):
        give(i, set())
    return got


def build(tasks_dir: Path, cfg) -> dict:
    B = cfg.ban_pairs
    rng = random.Random(B.seed)
    held = set(B.held_out)
    unknown = held - set(BANS)
    if unknown:
        raise SystemExit(f"held_out has unknown features: {sorted(unknown)}")
    feats = [f for f in BANS if f != "b:all"]
    head = prompts.PYTHON_PROMPT.format(ban="", statement="")

    statement, sols = {}, defaultdict(list)
    for r in read_jsonl(tasks_dir / "sft_train.jsonl"):
        text = r["messages"][-1]["content"]
        if not text.startswith(head):
            raise SystemExit(f"{r['task_id']}: unexpected prompt in sft_train.jsonl")
        statement[r["task_id"]] = text[len(head):]
        code = prompts.extract_code(r["response"])
        try:
            used_f = used_features(code, feats)
        except (SyntaxError, ValueError, TypeError):
            continue
        sols[r["task_id"]].append((r["response"], used_f))
    test = {t["task_id"]: t["statement"] for t in read_jsonl(tasks_dir / "eval.jsonl")}
    dropped = near_copies(statement, test, B.near_copy) | (set(statement) & set(test))

    cands = []
    for p in sorted(sols):
        if p in dropped:
            continue
        for f in feats:
            u = [r for r, fs in sols[p] if f in fs]
            a = [r for r, fs in sols[p] if f not in fs]
            if f not in held and len(u) >= B.min_use and len(a) >= B.min_avoid:
                cands.append((p, f, u, a))
    rng.shuffle(cands)
    # Rare features first, so that the per-problem limit is not spent on the common ones.
    freq = Counter(f for _, f, _, _ in cands)
    cands.sort(key=lambda c: freq[c[1]])
    per_p, per_f, used, pairs = Counter(), Counter(), Counter(), []
    for p, f, u, a in cands:
        if per_p[p] >= B.per_problem or per_f[f] >= B.per_feature:
            continue
        fits = [[r for r in rs if len(statement[p]) + len(r) <= B.max_chars] for rs in (u, a)]
        if not all(fits):
            continue
        # least-used solutions first: a program should not repeat across pairs if it can be avoided
        pick = []
        for rs in fits:
            rng.shuffle(rs)
            pick.append(min(rs, key=lambda r: used[(p, r)]))
            used[(p, pick[-1])] += 1
        per_p[p] += 1
        per_f[f] += 1
        pairs.append((p, f, *pick))

    unused = {p: {f for f in feats if f not in held and not any(f in fs for _, fs in sols[p])} for p in sols}
    n_all = len(pairs)
    while True:
        # Both ban files must use every ban sentence equally often. A feature that cannot be dealt
        # out in full (almost every problem has a for loop) loses that many of its own pairs.
        stock = Counter(f for _, f, _, _ in pairs)
        trivial = deal([unused[p] for p, _, _, _ in pairs], stock)
        if all(trivial):
            break
        surplus = stock - Counter(t for t in trivial if t)
        keep = []
        for x in reversed(pairs):
            if surplus[x[1]] > 0:
                surplus[x[1]] -= 1
            else:
                keep.append(x)
        pairs = keep[::-1]
    kept = [(*x, t) for x, t in zip(pairs, trivial)]
    rng.shuffle(kept)

    files = {"banpair": [], "bantriv": [], "banplain": []}
    for p, f, user, avoider, triv in kept:
        for name, ban in (("banpair", f), ("bantriv", triv), ("banplain", None)):
            for feature, response in ((None, user), (ban, avoider)):
                task = {"statement": statement[p]} | ({"ban": {"phrase": BANS[feature]}} if feature else {})
                files[name].append({"task_id": p, "ban": feature, "contrast": f,
                                    "messages": prompts.messages(task), "response": response})
    for name, rows in files.items():
        write_jsonl(tasks_dir / f"sft_{name}.jsonl", rows)
    info = {"rows_per_file": len(kept) * 2, "pairs": len(kept), "problems": len({k[0] for k in kept}),
            "near_copies_dropped": sorted(dropped), "pairs_dropped_to_balance_bans": n_all - len(kept),
            "distinct_programs": len({(p, r) for p, _, u, a, _ in kept for r in (u, a)}),
            "bans_paired": dict(Counter(k[1] for k in kept).most_common()),
            "bans_trivial": dict(Counter(k[4] for k in kept).most_common())}
    return info
