"""The two figures of the paper, drawn from the saved summaries (no model output is read here).

  fig_alike.pdf   how alike two programs are: people against each model (dot and 95% interval)
  fig_ban.pdf     share of answers that use the banned feature, without and with the ban, per model

Usage:  python analysis/figures.py --root results --out paper/figures
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
BLUE, BLUE_LIGHT = "#257de0", "#84b9f3"
ORDER = ["qwen05", "qwen", "qwen3b", "qwen7b", "deepseek", "deepseek7b"]

plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": MUTED, "axes.linewidth": 0.6,
                     "xtick.color": MUTED, "ytick.color": INK, "text.color": INK, "axes.labelcolor": INK,
                     "pdf.fonttype": 42})


def _clean(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=2)
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def alike(S: dict, out: Path):
    o = S["all.alike"]
    label = {m: v["label"] for m, v in S["models"].items()}
    five = o["correct_only"]["common"]["five"]
    panels = [
        (f"Correct programs\n(the same {five['n']} problems)", five["people"], [(m, five[m]) for m in ORDER if m in five]),
        (f"All programs that parse\n({S['n_tasks']} problems)", o["within"]["human"], [(m, o["within"][m]) for m in ORDER]),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.15), sharex=True)
    for ax, (title, people, rows) in zip(axes, panels):
        names = ["Two people"] + [label[m] for m, _ in rows]
        vals = [people] + [v for _, v in rows]
        ys = list(range(len(names)))[::-1]
        ax.axvline(people["est"], color=MUTED, linewidth=0.8, linestyle=(0, (3, 2)), zorder=1)
        for y, v, first in zip(ys, vals, [True] + [False] * len(rows)):
            c = MUTED if first else BLUE
            ax.plot([v["lo"], v["hi"]], [y, y], color=c, linewidth=1.6, solid_capstyle="round", zorder=2)
            ax.plot(v["est"], y, "o", color=c, markersize=5, markeredgecolor="white", markeredgewidth=0.8, zorder=3)
            ax.annotate(f"{v['est']:.2f}", (v["hi"], y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=7, color=INK)
        ax.set_yticks(ys)
        ax.set_yticklabels(names)
        ax.set_ylim(-0.6, len(names) - 0.4)
        ax.set_title(title, fontsize=8, loc="left", color=INK)
        ax.set_xlabel("How alike two programs are (0 to 1)")
        _clean(ax)
    axes[0].set_xlim(0.25, 0.72)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(out / "fig_alike.pdf")
    fig.savefig(out / "fig_alike.png", dpi=200)
    plt.close(fig)


def ban(B: dict, out: Path):
    rows = [r for r in B["rows"] if r["suite"] == "sban"]
    fig, ax = plt.subplots(figsize=(3.03, 1.9))
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        ax.plot([r["use_ban"], r["use_free"]], [y, y], color=BLUE_LIGHT, linewidth=1.6, solid_capstyle="round", zorder=1)
        ax.plot(r["use_free"], y, "o", color=BLUE_LIGHT, markersize=5.5, markeredgecolor="white", markeredgewidth=0.8, zorder=2)
        ax.plot(r["use_ban"], y, "o", color=BLUE, markersize=5.5, markeredgecolor="white", markeredgewidth=0.8, zorder=3)
        ax.annotate(f"-{r['cut']['est']:.0%}", (r["use_free"], y), xytext=(5, 0), textcoords="offset points", va="center",
                    fontsize=7, color=INK)
    top = rows[0]
    ax.annotate("with the ban", (top["use_ban"], ys[0]), xytext=(0, 7), textcoords="offset points", ha="right", fontsize=7, color=INK)
    ax.annotate("no ban", (top["use_free"], ys[0]), xytext=(0, 7), textcoords="offset points", ha="left", fontsize=7, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([r["label"] for r in rows])
    ax.set_ylim(-0.6, len(rows) - 0.1)
    ax.set_xlim(0.15, 0.5)
    ax.set_xticks([0.2, 0.3, 0.4, 0.5])
    ax.set_xticklabels(["20%", "30%", "40%", "50%"])
    ax.set_xlabel("Answers that use the banned feature")
    _clean(ax)
    fig.tight_layout()
    fig.savefig(out / "fig_ban.pdf")
    fig.savefig(out / "fig_ban.png", dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results")
    ap.add_argument("--out", default="paper/figures")
    a = ap.parse_args()
    root, out = Path(a.root), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    alike(json.loads((root / "analysis/uniformity/uniformity.json").read_text()), out)
    ban(json.loads((root / "analysis/ban_following/summary.json").read_text()), out)
    print("figures written to", out)


if __name__ == "__main__":
    main()
