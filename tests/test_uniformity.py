"""analysis/uniformity.py: the pair scores equal a brute-force count over all pairs of programs."""
import itertools
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.uniformity import calls_only, pair_scores, used_only  # noqa: E402

FEATS = ["c:for", "c:sort", "b:sum", "a:join", "c:while", "m:math", "f:math.gcd"]


def _jaccard(a, b):
    return 1.0 if not a and not b else len(a & b) / len(a | b)


def test_pair_scores_match_brute_force():
    rng = random.Random(1)
    A = [frozenset(rng.sample(FEATS, rng.randint(0, 3))) for _ in range(23)]
    B = [frozenset(rng.sample(FEATS, rng.randint(0, 2))) for _ in range(11)]
    sets = sorted(set(A) | set(B), key=sorted)
    groups = {"A": np.array([A.count(s) for s in sets]), "B": np.array([B.count(s) for s in sets]),
              "empty": np.zeros(len(sets), int), "one": np.eye(len(sets), dtype=int)[0]}
    for keep in (None, calls_only, used_only):
        k = (lambda s: s) if keep is None else (lambda s: frozenset(f for f in s if keep(f)))
        r = pair_scores(sets, groups, keep)
        within = [(k(a), k(b)) for a, b in itertools.combinations(A, 2)]
        cross = [(k(a), k(b)) for a in A for b in B]
        assert abs(r["alike"][("A", "A")] - np.mean([_jaccard(a, b) for a, b in within])) < 1e-6
        assert abs(r["identical"][("A", "A")] - np.mean([a == b for a, b in within])) < 1e-9
        assert abs(r["alike"][("A", "B")] - np.mean([_jaccard(a, b) for a, b in cross])) < 1e-6
        assert abs(r["identical"][("A", "B")] - np.mean([a == b for a, b in cross])) < 1e-9
        # a pair cannot be drawn from an empty group, or within a group of one program
        assert r["alike"][("empty", "empty")] is None and r["alike"][("A", "empty")] is None
        assert r["alike"][("one", "one")] is None
        assert r["n"] == {"A": 23, "B": 11, "empty": 0, "one": 1}


def test_score_does_not_depend_on_sample_size():
    """Doubling every program count leaves the cross score unchanged and moves the within score only
    through the missing self-pairs (so the score is about the source, not about how much was sampled)."""
    sets = [frozenset({"c:sort"}), frozenset({"b:sum"}), frozenset()]
    w = np.array([6, 3, 1])
    a = pair_scores(sets, {"A": w, "B": np.array([1, 1, 2])})
    b = pair_scores(sets, {"A": w * 50, "B": np.array([1, 1, 2]) * 7})
    assert abs(a["alike"][("A", "B")] - b["alike"][("A", "B")]) < 1e-9
    p = w / w.sum()
    assert abs(b["identical"][("A", "A")] - float(p @ p)) < 2e-3
