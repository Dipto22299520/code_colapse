"""Linear probe per layer, against a shuffled-label baseline (CPU, numpy only).

For each target with enough tasks in both classes and each layer of each activation set:
  - k-fold cross-validation, folds stratified on the real labels with the fixed seed;
  - inside each fold: standardise on the training tasks, project on their top principal
    components (whitened), fit L2 logistic regression (Newton);
  - out-of-fold AUC and balanced accuracy;
  - shuffled-label baseline: the same folds and projections, labels permuted within each fold
    `--shuffles` times; reports their mean and 95th percentile and a permutation p-value per layer.
  - every layer sees the same permutations, so the best layer is also tested against the best
    layer of each shuffle (`p_best_corrected`, family-wise over layers); report that one.
The projection does not depend on the labels, so it is computed once per fold and layer.

`--text-baseline` adds a pseudo-layer "text": hashed bag of words of the task statement, so a
probe that only reads the problem's wording has a number to beat.

  python -m analysis.mech.probes --root <ROOT> --acts qwen/base,qwen-pt/base \\
      --labels <ROOT>/analysis/mech/labels_qwen-pt_base__qwen_base.jsonl --text-baseline
"""
from __future__ import annotations

import argparse
import re
import zlib
from pathlib import Path

import numpy as np

from collapse.io import read_jsonl

from .common import SEED, log_run


def auc(y: np.ndarray, s: np.ndarray) -> float:
    """Area under the ROC curve (Mann-Whitney, ties averaged)."""
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s))
    sv = s[order]
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    n1 = y.sum()
    n0 = len(y) - n1
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n0 * n1))


def balanced_acc(y, p) -> float:
    pred = p >= 0.5
    return float(((pred[y == 1]).mean() + (~pred[y == 0]).mean()) / 2)


def folds(y: np.ndarray, k: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    f = np.empty(len(y), int)
    for c in (0, 1):
        idx = np.flatnonzero(y == c)
        rng.shuffle(idx)
        f[idx] = np.arange(len(idx)) % k
    return f


def project(Xtr: np.ndarray, Xte: np.ndarray, dim: int):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd[sd < 1e-6] = 1.0
    Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd
    U, S, Vt = np.linalg.svd(Ztr, full_matrices=False)
    r = int(min(dim, (S > 1e-6 * S[0]).sum())) if S.size and S[0] > 0 else 0
    if r == 0:
        return np.zeros((len(Xtr), 0)), np.zeros((len(Xte), 0))
    scale = S[:r] / np.sqrt(len(Xtr))
    return Ztr @ Vt[:r].T / scale, Zte @ Vt[:r].T / scale


def fit_predict(Ztr, ytr, Zte, l2: float, iters: int = 50) -> np.ndarray:
    A = np.hstack([Ztr, np.ones((len(Ztr), 1))])
    B = np.hstack([Zte, np.ones((len(Zte), 1))])
    reg = np.full(A.shape[1], l2)
    reg[-1] = 0.0
    w = np.zeros(A.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(A @ w, -30, 30)))
        g = A.T @ (p - ytr) + reg * w
        H = (A * (p * (1 - p))[:, None]).T @ A + np.diag(reg) + 1e-8 * np.eye(A.shape[1])
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-7:
            break
    return 1 / (1 + np.exp(-np.clip(B @ w, -30, 30)))


def probe(X: np.ndarray, y: np.ndarray, *, k: int = 5, dim: int = 32, l2: float = 1.0,
          shuffles: int = 100, seed: int = SEED) -> dict:
    y = y.astype(float)
    f = folds(y, k, seed)
    proj = [project(X[f != i], X[f == i], dim) for i in range(k)]
    rng = np.random.default_rng(seed + 1)

    def oof(labels):
        p = np.empty(len(labels))
        for i, (Ztr, Zte) in enumerate(proj):
            p[f == i] = fit_predict(Ztr, labels[f != i], Zte, l2)
        return p

    p = oof(y)
    real_auc, real_bacc = auc(y, p), balanced_acc(y, p)
    sh = []
    for _ in range(shuffles):
        # permute within each fold: every fold keeps the real class balance, as in the real
        # run (a global permutation unbalances the stratified folds and biases the null low)
        ys = y.copy()
        for i in range(k):
            m = f == i
            ys[m] = rng.permutation(y[m])
        ps = oof(ys)
        sh.append((auc(ys, ps), balanced_acc(ys, ps)))
    sh = np.array(sh) if sh else np.full((1, 2), np.nan)
    return {"auc": real_auc, "bal_acc": real_bacc,
            "shuf_auc_mean": float(sh[:, 0].mean()), "shuf_auc_p95": float(np.quantile(sh[:, 0], 0.95)),
            "shuf_bacc_mean": float(sh[:, 1].mean()),
            "p_auc": float((1 + (sh[:, 0] >= real_auc).sum()) / (1 + len(sh))) if shuffles else None,
            "_shuf_aucs": sh[:, 0]}


def text_features(statements: list[str], dim: int = 2048) -> np.ndarray:
    X = np.zeros((len(statements), dim))
    for i, s in enumerate(statements):
        for w in re.findall(r"[a-z]+|\d+|[^\sa-z\d]", s.lower()):
            X[i, zlib.crc32(w.encode()) % dim] += 1
    return np.log1p(X)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--acts", required=True, help="comma list of <model>/<ckpt> under <root>/analysis/mech/acts")
    ap.add_argument("--labels", required=True, type=Path)
    ap.add_argument("--targets", default=None, help="regex on target names (default: all with enough data)")
    ap.add_argument("--min-class", type=int, default=15, help="tasks needed in each class")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--dim", type=int, default=32, help="principal components kept inside each fold")
    ap.add_argument("--l2", type=float, default=1.0)
    ap.add_argument("--shuffles", type=int, default=100)
    ap.add_argument("--layers", default=None, help="comma list of layer indices (default: all)")
    ap.add_argument("--text-baseline", action="store_true")
    ap.add_argument("--tasks", default="eval.jsonl")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)
    import pandas as pd

    from .activations import load

    labels = {r["task_id"]: r["targets"] for r in read_jsonl(a.labels)}
    names = sorted({k for t in labels.values() for k in t})
    if a.targets:
        names = [n for n in names if re.search(a.targets, n)]
    sets = {}
    for spec in a.acts.split(","):
        ids, acts, meta = load(a.root / "analysis" / "mech" / "acts" / spec)
        sets[spec] = (ids, acts, meta)
    statements = {t["task_id"]: t["statement"] for t in read_jsonl(a.root / "tasks" / a.tasks)}
    rows, corrected = [], {}
    for name in names:
        for spec, (ids, acts, meta) in sets.items():
            pos = {t: i for i, t in enumerate(ids)}
            keep = [t for t in ids if labels.get(t, {}).get(name) is not None]
            y = np.array([labels[t][name] for t in keep])
            if min((y == 0).sum(), (y == 1).sum()) < a.min_class:
                continue
            idx = np.array([pos[t] for t in keep])
            layers = [int(x) for x in a.layers.split(",")] if a.layers else range(acts.shape[1])
            real, shuf = [], []
            for layer in layers:
                X = acts[idx, layer].astype(np.float64)
                r = probe(X, y, k=a.folds, dim=a.dim, l2=a.l2, shuffles=a.shuffles, seed=a.seed)
                shuf.append(r.pop("_shuf_aucs"))
                real.append(r["auc"])
                rows.append({"target": name, "acts": spec, "layer": layer, "n": len(y), "n_pos": int(y.sum())} | r)
            if a.shuffles:
                best_shuf = np.max(np.stack(shuf), axis=0)
                corrected[name, spec] = float((1 + (best_shuf >= max(real)).sum()) / (1 + len(best_shuf)))
            if a.text_baseline and spec == next(iter(sets)):
                X = text_features([statements[t] for t in keep])
                r = probe(X, y, k=a.folds, dim=a.dim, l2=a.l2, shuffles=a.shuffles, seed=a.seed)
                r.pop("_shuf_aucs")
                rows.append({"target": name, "acts": "text", "layer": -1, "n": len(y), "n_pos": int(y.sum())} | r)
        print(f"{name}: done", flush=True)
    if not rows:
        raise SystemExit(f"no target has >= {a.min_class} tasks in each class")
    df = pd.DataFrame(rows)
    out = a.out or a.labels.with_name("probes_" + a.labels.stem.removeprefix("labels_") + ".csv")
    df.to_csv(out, index=False)
    best = df[df["acts"] != "text"].sort_values("auc").groupby(["target", "acts"]).tail(1)
    md = ["| target | acts | best layer | n (pos) | AUC | shuffled mean / p95 | p, corrected over layers | text-baseline AUC |",
          "|---|---|---|---|---|---|---|---|"]
    for _, r in best.sort_values(["target", "acts"]).iterrows():
        tb = df[(df["target"] == r["target"]) & (df["acts"] == "text")]
        pc = corrected.get((r["target"], r["acts"]))
        pcs = "—" if pc is None else f"{pc:.3f}"
        tbs = f"{tb['auc'].iloc[0]:.3f}" if len(tb) else "—"
        md.append(f"| {r['target']} | {r['acts']} | {r['layer']} | {r['n']} ({r['n_pos']}) | {r['auc']:.3f} | "
                  f"{r['shuf_auc_mean']:.3f} / {r['shuf_auc_p95']:.3f} | {pcs} | {tbs} |")
    md += ["", "The p-value compares the best layer with the best layer of each label shuffle (same permutations "
           "for every layer). A probe that does not beat the text baseline may only be reading the problem's wording."]
    pd.DataFrame([{"target": t, "acts": s_, "p_best_corrected": v} for (t, s_), v in corrected.items()]).to_csv(
        out.with_name(out.stem + "_corrected.csv"), index=False)
    out.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    log_run(out.parent, "probes", seed=a.seed, layers=a.layers or "all",
            token_position=next(iter(sets.values()))[2].get("token_position"),
            acts=list(sets), labels=str(a.labels), out=str(out), folds=a.folds, dim=a.dim, l2=a.l2,
            shuffles=a.shuffles, min_class=a.min_class, targets=sorted(df["target"].unique().tolist()))
    print("\n".join(md))


if __name__ == "__main__":
    main()
