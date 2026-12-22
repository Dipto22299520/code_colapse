"""Collect all run metrics into tables and draw the paper's figures. CPU only.

Diversity is re-averaged per model over the tasks where *every* SFT checkpoint of that model
(base included) has at least m correct samples, so the curve compares like with like.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from .analyze import paired_bootstrap
from .io import read_json, read_jsonl, write_json

# Categorical slots 1-3 in fixed order (validated palette); humans are neutral ink.
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#e87ba4"]
HUMAN = "#52514e"
DIV_KEYS = ["distinct_approach", "distinct_ast", "approach_entropy", "pairwise_dist", "cluster_coverage",
            "mass_coverage", "soft_coverage", "kl_human_model", "rare_recall", "common_recall", "novel_share"]
LABELS = {"greedy_pass@1": "pass@1 (greedy)", "ece_tok": "ECE", "distinct_approach": "distinct approaches",
          "mass_coverage": "human solutions covered", "rare_recall": "rare human features used",
          "common_recall": "common human features used", "kl_human_model": "KL(human || model)",
          "soft_coverage": "human solutions covered (soft)", "sample_pass@1": "pass@1 (sampled)"}


def ckpt_step(name: str) -> int | None:
    if name == "base":
        return 0
    if name.startswith("step-"):
        return int(name[5:])
    return None


def _per_task(run: Path) -> dict:
    return {r["task_id"]: r for r in read_jsonl(run / "per_task.jsonl.gz")}


def curve(paths, suite: str, models: list[str], m_keys=DIV_KEYS) -> pd.DataFrame:
    rows = []
    for model in models:
        runs = [r for r in paths.runs(suite, model) if (r / "metrics.json").exists()]
        sft = [r for r in runs if ckpt_step(r.name) is not None]
        per = {r.name: _per_task(r) for r in runs}
        common = None
        for r in sft:
            ok = {t for t, x in per[r.name].items() if x.get("div")}
            common = ok if common is None else common & ok
        common = common or set()
        total = max((ckpt_step(r.name) for r in sft), default=1) or 1
        for r in runs:
            met = read_json(r / "metrics.json")
            row = {"model": model, "ckpt": r.name, "step": ckpt_step(r.name),
                   "frac": (ckpt_step(r.name) or 0) / total if ckpt_step(r.name) is not None else None,
                   "alpha": float(r.name.split("-")[1]) if r.name.startswith("interp-") else None,
                   "n_common": len(common)}
            for k in ("greedy_pass@1", "sample_pass@1", "pass@10", "pass@100", "solved_any",
                      "ece_tok", "ece_seq", "brier_tok", "mean_conf_tok"):
                row[k] = met.get(k)
            for name in ("tok", "seq"):
                ts = met.get(f"tempscale_{name}") or {}
                row[f"ts_{name}_T"] = ts.get("T")
                row[f"ts_{name}_ece_after"] = ts.get("ece_after")
            row["early10_entropy_share"] = (met.get("entropy") or {}).get("early10_share")
            row["mean_entropy"] = (met.get("entropy") or {}).get("mean")
            vals = [per[r.name][t]["div"] for t in common if per[r.name].get(t, {}).get("div")]
            for k in m_keys:
                xs = [v[k] for v in vals if k in v and not _nan(v[k])]
                row[k] = float(np.mean(xs)) if xs else None
            rows.append(row)
    df = pd.DataFrame(rows)
    if len(df):
        df["order"] = df["step"].fillna(1e12) + df["alpha"].fillna(0)
        df = df.sort_values(["model", "order"]).drop(columns="order")
    return df


def human_row(paths, common_by_model: dict[str, set]) -> dict[str, dict]:
    """Human reference values on each model's common task set."""
    hdir = paths.root / "runs" / "py" / "_human"
    if not (hdir / "per_task.jsonl.gz").exists():
        return {}
    per = _per_task(hdir)
    out = {}
    for model, common in common_by_model.items():
        vals = [per[t]["div"] for t in common if per.get(t, {}).get("div")]
        out[model] = {k: float(np.mean([v[k] for v in vals if not _nan(v[k])])) for k in DIV_KEYS if vals}
    return out


def _nan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def _style(ax, ylabel, xlabel=None):
    ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e5e4e0", linewidth=0.6)
    ax.set_axisbelow(True)


def headline(df: pd.DataFrame, humans: dict, out: Path, keys, xlabel="share of SFT steps"):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sft = df[df["step"].notna()]
    fig, axes = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.0))
    for ax, k in zip(np.atleast_1d(axes), keys):
        for i, (model, g) in enumerate(sft.groupby("model", sort=False)):
            g = g.dropna(subset=[k])
            ax.plot(g["frac"], g[k], color=COLORS[i % len(COLORS)], lw=2, marker="o", ms=4, label=model)
            if k in DIV_KEYS and model in humans and k in humans[model]:
                ax.axhline(humans[model][k], color=COLORS[i % len(COLORS)], lw=1, ls=":", alpha=0.8)
        _style(ax, LABELS.get(k, k), xlabel)
    np.atleast_1d(axes)[0].legend(frameon=False, fontsize=8)
    if humans:
        fig.text(0.99, 0.01, "dotted: human solutions, same task set", ha="right", fontsize=7, color=HUMAN)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def interp_plot(df: pd.DataFrame, out: Path):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.0))
    for i, (model, g) in enumerate(df.groupby("model", sort=False)):
        last = g[g["step"].notna()]["step"].max()
        pts = []
        for _, r in g.iterrows():
            a = 0.0 if r["ckpt"] == "base" else 1.0 if r["step"] == last else r["alpha"]
            if a is not None and not _nan(a):
                pts.append((a, r["greedy_pass@1"], r["mass_coverage"]))
        pts.sort()
        if len(pts) < 2:
            continue
        a, p, c = zip(*pts)
        axes[0].plot(a, p, color=COLORS[i % len(COLORS)], lw=2, marker="o", ms=4, label=model)
        axes[1].plot(a, c, color=COLORS[i % len(COLORS)], lw=2, marker="o", ms=4)
    _style(axes[0], "pass@1 (greedy)", "mixing ratio α (0 = base, 1 = tuned)")
    _style(axes[1], "human solutions covered", "mixing ratio α (0 = base, 1 = tuned)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def entropy_plot(paths, models, out: Path):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(models), figsize=(3.3 * len(models), 3.0), squeeze=False)
    for ax, model in zip(axes[0], models):
        runs = [r for r in paths.runs("py", model) if ckpt_step(r.name) is not None and (r / "metrics.json").exists()]
        if not runs:
            continue
        runs.sort(key=lambda r: ckpt_step(r.name))
        for r, color, label in [(runs[0], COLORS[0], "base"), (runs[-1], COLORS[1], "tuned (last)")]:
            e = read_json(r / "metrics.json").get("entropy")
            if e:
                xs = np.arange(len(e["by_pos"]))
                ys = np.array([np.nan if v is None else v for v in e["by_pos"]], float)
                ys[np.array(e["by_pos_n"]) < 30] = np.nan
                ax.plot(xs, ys, color=color, lw=1.5, label=label)
        ax.set_xscale("symlog", linthresh=10)
        _style(ax, "token entropy (nats)", "output token position")
        ax.set_title(model, fontsize=9)
    axes[0][0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def cost_table(paths, models) -> pd.DataFrame:
    rows = []
    for model in models:
        for r in paths.runs("ban", model):
            if (r / "metrics.json").exists():
                rows.append({"model": model, "ckpt": r.name} | read_json(r / "metrics.json"))
    return pd.DataFrame(rows)


def cost_stats(paths, models, base="base") -> dict:
    """Paired (per task) success under the ban: tuned minus base."""
    out = {}
    for model in models:
        runs = {r.name: r for r in paths.runs("ban", model) if (r / "judged.jsonl.gz").exists()}
        steps = [n for n in runs if ckpt_step(n)]
        if base not in runs or not steps:
            continue
        tuned = max(steps, key=ckpt_step)

        def succ(r):
            return {x["task_id"]: sum(p and c for p, c in zip(x["passes"], x["compliant"])) / len(x["passes"])
                    for x in read_jsonl(runs[r] / "judged.jsonl.gz")}

        a, b = succ(base), succ(tuned)
        ids = sorted(set(a) & set(b))
        out[model] = {"tuned": tuned} | paired_bootstrap([a[i] for i in ids], [b[i] for i in ids])
    return out


def cost_plot(df: pd.DataFrame, out: Path):
    import matplotlib.pyplot as plt

    if df.empty:
        return
    df = df.copy()
    df["is_base"] = df["ckpt"] == "base"
    last = df[~df["is_base"]].groupby("model")["ckpt"].max()
    keep = df[df["is_base"] | df.apply(lambda r: last.get(r["model"]) == r["ckpt"], axis=1)]
    models = list(dict.fromkeys(keep["model"]))
    fig, ax = plt.subplots(figsize=(1.6 * len(models) + 1.5, 3.0))
    w = 0.36
    for j, (lab, isb, color) in enumerate([("base", True, COLORS[0]), ("tuned", False, COLORS[1])]):
        ys = [keep[(keep["model"] == m) & (keep["is_base"] == isb)]["success"].mean() for m in models]
        bars = ax.bar(np.arange(len(models)) + (j - 0.5) * (w + 0.02), ys, w, color=color, label=lab)
        ax.bar_label(bars, fmt="%.2f", fontsize=7, padding=2)
    ax.set_xticks(np.arange(len(models)), models)
    _style(ax, "success with favourite banned")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)

SHARED_BANS = ("sban", "sban-syn")
SHARED_CONTROLS = ("ctl-self", "ctl-neutral", "ctl-prefix")


def shared_ban(paths, models) -> tuple[pd.DataFrame, dict]:
    """Plan v2 shared bans. One row per (suite, model, checkpoint), plus paired statistics of
    every checkpoint against base on the same tasks:
      success        solved with the banned feature absent
      cost_vs_self   success under the self-evident control minus success under the ban
                     (the ban's cost beyond "any added constraint hurts")
    `unconstrained_pass` is the sampled pass rate without a ban on the same tasks, for matching.
    """
    rows, stats = [], {}
    for model in models:
        per = {}
        for suite in SHARED_BANS + SHARED_CONTROLS:
            for r in paths.runs(suite, model):
                if (r / "per_task.jsonl.gz").exists():
                    per[suite, r.name] = _per_task(r)
        free = {r.name: _per_task(r) for r in paths.runs("py", model) if (r / "per_task.jsonl.gz").exists()}
        for (suite, ck), P in sorted(per.items()):
            row = {"suite": suite, "model": model, "ckpt": ck, "n_tasks": len(P)}
            for k in ("success", "violated", "complied_failed", "pass_ignoring_ban"):
                row[k] = float(np.mean([x[k] for x in P.values()]))
            F = free.get(ck, {})
            ids = [t for t in P if t in F]
            row["unconstrained_pass"] = float(np.mean([F[t]["pass@1"] for t in ids])) if ids else None
            row["unconstrained_greedy"] = float(np.mean([bool(F[t]["greedy_pass"]) for t in ids])) if ids else None
            rows.append(row)
        for suite in SHARED_BANS:
            fam = model.split(".")[0]  # a regime is compared with its family's base model
            base = per.get((suite, "base")) or (
                _per_task(paths.run(suite, fam, "base")) if (paths.run(suite, fam, "base") / "per_task.jsonl.gz").exists() else None)
            if not base:
                continue
            for (s2, ck), P in sorted(per.items()):
                if s2 != suite or ck == "base":
                    continue
                ids = sorted(set(base) & set(P))
                if not ids:
                    continue
                st = {"success": paired_bootstrap([base[t]["success"] for t in ids], [P[t]["success"] for t in ids])}
                c0, c1 = per.get(("ctl-self", "base")), per.get(("ctl-self", ck))
                if c0 and c1:
                    cid = [t for t in ids if t in c0 and t in c1]
                    if cid:
                        st["cost_vs_self"] = paired_bootstrap([c0[t]["success"] - base[t]["success"] for t in cid],
                                                              [c1[t]["success"] - P[t]["success"] for t in cid])
                if free.get("base") and free.get(ck):
                    fid = [t for t in ids if t in free["base"] and t in free[ck]]
                    if fid:
                        st["unconstrained_pass"] = paired_bootstrap([free["base"][t]["pass@1"] for t in fid],
                                                                    [free[ck][t]["pass@1"] for t in fid])
                stats.setdefault(model, {}).setdefault(suite, {})[ck] = st
    return pd.DataFrame(rows), stats


def run(paths, cfg) -> None:
    rep = paths.report
    rep.mkdir(parents=True, exist_ok=True)
    models = paths.models("py", cfg)
    stats = {}
    if models:
        df = curve(paths, "py", models)
        df.to_csv(rep / "py_curve.csv", index=False)
        common = {}
        for model in models:
            sft = [r for r in paths.runs("py", model) if ckpt_step(r.name) is not None and (r / "per_task.jsonl.gz").exists()]
            sets = [{t for t, x in _per_task(r).items() if x.get("div")} for r in sft]
            common[model] = set.intersection(*sets) if sets else set()
        humans = human_row(paths, common)
        write_json(rep / "human_reference.json", humans)
        headline(df, humans, rep / "fig1_headline.png",
                 ["greedy_pass@1", "ece_tok", "distinct_approach", "mass_coverage"])
        headline(df, humans, rep / "fig2_human_coverage.png",
                 ["soft_coverage", "kl_human_model", "common_recall", "rare_recall"])
        interp_plot(df, rep / "fig5_interpolation.png")
        entropy_plot(paths, models, rep / "fig4_entropy.png")
        # base vs last checkpoint, paired over the common tasks
        for model in models:
            sft = sorted([r for r in paths.runs("py", model) if ckpt_step(r.name) is not None
                          and (r / "per_task.jsonl.gz").exists()], key=lambda r: ckpt_step(r.name))
            if len(sft) < 2:
                continue
            a, b = _per_task(sft[0]), _per_task(sft[-1])
            ids = sorted(common[model])
            stats[model] = {k: paired_bootstrap([a[i]["div"][k] for i in ids], [b[i]["div"][k] for i in ids])
                            for k in ("distinct_approach", "mass_coverage", "soft_coverage", "rare_recall")
                            if ids and not any(_nan(a[i]["div"][k]) or _nan(b[i]["div"][k]) for i in ids)}
            both = [i for i in a if i in b and a[i]["greedy_pass"] is not None and b[i]["greedy_pass"] is not None]
            stats[model]["greedy_pass@1"] = paired_bootstrap([a[i]["greedy_pass"] for i in both],
                                                             [b[i]["greedy_pass"] for i in both])
    cost = cost_table(paths, list(cfg.models))
    if not cost.empty:
        cost.to_csv(rep / "cost.csv", index=False)
        cost_plot(cost, rep / "fig3_cost.png")
        stats["cost"] = cost_stats(paths, list(cfg.models))
    sb, sb_stats = shared_ban(paths, sorted({m for s in SHARED_BANS + SHARED_CONTROLS for m in paths.models(s, cfg)}))
    if not sb.empty:
        sb.to_csv(rep / "shared_ban.csv", index=False)
        stats["shared_ban"] = sb_stats
    sql_models = [m for m in cfg.models if paths.runs("sql", m)]
    if sql_models:
        sdf = curve(paths, "sql", sql_models, ["distinct_approach", "distinct_ast", "approach_entropy", "pairwise_dist"])
        sdf.to_csv(rep / "sql_curve.csv", index=False)
        headline(sdf, {}, rep / "fig6_sql_control.png", ["greedy_pass@1", "ece_tok", "distinct_approach"])
    write_json(rep / "stats.json", stats)
    print(f"report written to {rep}")
