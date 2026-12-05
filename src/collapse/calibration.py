"""Calibration of the greedy answer, plus the post-hoc temperature-scaling null control."""
from __future__ import annotations

import math

import numpy as np


def ece(conf, correct, n_bins: int = 10) -> float:
    """Expected calibration error with equal-width bins."""
    conf, correct = np.asarray(conf, float), np.asarray(correct, float)
    if len(conf) == 0:
        return float("nan")
    idx = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    err = 0.0
    for b in range(n_bins):
        sel = idx == b
        if sel.any():
            err += sel.mean() * abs(conf[sel].mean() - correct[sel].mean())
    return float(err)


def brier(conf, correct) -> float:
    conf, correct = np.asarray(conf, float), np.asarray(correct, float)
    return float(np.mean((conf - correct) ** 2)) if len(conf) else float("nan")


def reliability(conf, correct, n_bins: int = 10) -> list[dict]:
    conf, correct = np.asarray(conf, float), np.asarray(correct, float)
    idx = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    return [{"bin": b, "n": int((idx == b).sum()),
             "conf": float(conf[idx == b].mean()) if (idx == b).any() else None,
             "acc": float(correct[idx == b].mean()) if (idx == b).any() else None}
            for b in range(n_bins)]


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k (Chen et al., 2021)."""
    if n - c < k:
        return 1.0
    return 1.0 - math.prod(1.0 - k / i for i in range(n - c + 1, n + 1))


def bernoulli_nll(conf, correct) -> float:
    p = np.clip(np.asarray(conf, float), 1e-6, 1 - 1e-6)
    y = np.asarray(correct, float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def temperature_scaling(conf_by_T: np.ndarray, temps: list[float], correct, seed: int = 0, n_bins: int = 10) -> dict:
    """conf_by_T[i, j] is task i's confidence when logits are divided by temps[j].

    Picks T by NLL on a random half of tasks and reports ECE on the other half. The greedy
    output, and so pass@1, is the same at every T; sampling diversity is not touched at all.
    """
    conf_by_T, correct = np.asarray(conf_by_T, float), np.asarray(correct, float)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(correct))
    fit, ev = perm[: len(perm) // 2], perm[len(perm) // 2:]
    j1 = temps.index(1.0)
    best = min(range(len(temps)), key=lambda j: bernoulli_nll(conf_by_T[fit, j], correct[fit]))
    return {"T": temps[best],
            "ece_before": ece(conf_by_T[ev, j1], correct[ev], n_bins),
            "ece_after": ece(conf_by_T[ev, best], correct[ev], n_bins),
            "nll_before": bernoulli_nll(conf_by_T[ev, j1], correct[ev]),
            "nll_after": bernoulli_nll(conf_by_T[ev, best], correct[ev])}
