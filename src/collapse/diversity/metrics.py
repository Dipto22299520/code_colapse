"""Diversity of correct programs, and how much of the human solution space they cover.

Everything is computed on the *correct* outputs only, and on a fixed-size random subset of
them (rarefaction, `m` programs, averaged over `reps` draws), so a checkpoint that solves a
task more often does not look more or less diverse just because it has more programs.

Human clusters. For each task the accepted human solutions are grouped by their approach
sets: leader clustering in order of frequency, joining the first leader with Jaccard >= tau.
This partition is fixed per task, so every checkpoint is measured against the same clusters.
A model program belongs to the first cluster whose leader it matches at >= tau, else to a
"novel" bucket.
"""
from __future__ import annotations

import math
import random
from collections import Counter


def jaccard(a: frozenset, b: frozenset) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


class HumanSpace:
    def __init__(self, approaches: list[frozenset], tau: float, rare: float):
        self.tau = tau
        self.n = len(approaches)
        freq = Counter(approaches)
        self.leaders: list[frozenset] = []
        mass: Counter = Counter()
        for a, c in sorted(freq.items(), key=lambda kv: (-kv[1], sorted(kv[0]))):
            k = self._match(a)
            if k is None:
                self.leaders.append(a)
                k = len(self.leaders) - 1
            mass[k] += c
        self.mass = [mass[k] / self.n for k in range(len(self.leaders))]
        self.unique = list(freq.items())  # (approach, count)
        self._cache: dict = {}
        feat = Counter(f for a in approaches for f in a)
        self.feature_share = {f: c / self.n for f, c in feat.items()}
        self.rare = {f for f, s in self.feature_share.items() if s < rare}
        self.common = set(self.feature_share) - self.rare

    def _match(self, a: frozenset) -> int | None:
        for k, l in enumerate(self.leaders):
            if jaccard(a, l) >= self.tau:
                return k
        return None

    def assign(self, a: frozenset) -> int:
        if a not in self._cache:
            k = self._match(a)
            self._cache[a] = -1 if k is None else k
        return self._cache[a]

    def soft_coverage(self, model: set[frozenset]) -> float:
        """Share of human solutions with some model program at Jaccard >= tau."""
        return sum(c for h, c in self.unique if any(jaccard(h, a) >= self.tau for a in model)) / self.n


def entropy(counts) -> float:
    n = sum(counts)
    return -sum(c / n * math.log(c / n) for c in counts if c) if n else 0.0


def _one_draw(progs: list[dict], hs: HumanSpace | None, alpha: float) -> dict:
    appr = [frozenset(p["approach"]) for p in progs]
    m = len(progs)
    out = {
        "distinct_ast": len({p["ast_hash"] for p in progs}),
        "distinct_approach": len(set(appr)),
        "approach_entropy": entropy(Counter(appr).values()),
        "pairwise_dist": (sum(1 - jaccard(appr[i], appr[j]) for i in range(m) for j in range(i + 1, m))
                          / (m * (m - 1) / 2)) if m > 1 else 0.0,
    }
    if hs is None:
        return out
    clusters = [hs.assign(a) for a in appr]
    hit = set(clusters) - {-1}
    K = len(hs.leaders)
    used = set().union(*appr) if appr else set()
    model_dist = Counter(clusters)
    # KL(human || model) over the human clusters plus the novel bucket, additively smoothed.
    p = hs.mass + [0.0]
    q = [model_dist.get(k, 0) for k in range(K)] + [model_dist.get(-1, 0)]
    qs = [(c + alpha) / (m + alpha * (K + 1)) for c in q]
    out |= {
        "cluster_coverage": len(hit) / K,                       # share of human clusters hit
        "mass_coverage": sum(hs.mass[k] for k in hit),          # share of human solutions in a hit cluster
        "soft_coverage": hs.soft_coverage(set(appr)),
        "novel_share": model_dist.get(-1, 0) / m,
        "kl_human_model": sum(pi * math.log(pi / qi) for pi, qi in zip(p, qs) if pi > 0),
        "rare_recall": len(hs.rare & used) / len(hs.rare) if hs.rare else float("nan"),
        "common_recall": len(hs.common & used) / len(hs.common) if hs.common else float("nan"),
        "distinct_clusters": len(set(clusters)),
    }
    return out


def task_diversity(progs: list[dict], hs: HumanSpace | None, m: int, reps: int, alpha: float,
                   seed: int) -> dict | None:
    """Average over `reps` random subsets of size m; None when fewer than m correct programs."""
    if len(progs) < m:
        return None
    rng = random.Random(seed)
    draws = [_one_draw(rng.sample(progs, m) if len(progs) > m else progs, hs, alpha)
             for _ in range(reps if len(progs) > m else 1)]
    keys = draws[0].keys()
    return {k: _nanmean([d[k] for d in draws]) for k in keys}


def _nanmean(xs):
    xs = [x for x in xs if not (isinstance(x, float) and math.isnan(x))]
    return sum(xs) / len(xs) if xs else float("nan")
