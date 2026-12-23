"""Per-run metrics (CPU): accuracy, calibration, diversity, coverage, entropy profile.

metrics(run) -> <run>/metrics.json   (aggregates)
                <run>/per_task.jsonl.gz (one row per task, for paired tests and the hand check)
Also handles the human pseudo-run (the reference line in every diversity plot) and the
ban-experiment summary.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from pathlib import Path

import numpy as np

from . import calibration as cal
from . import prompts
from .diversity.features import BANS, ban_tier, describe, describe_sql, violates
from .diversity.metrics import HumanSpace, task_diversity
from .io import read_jsonl, write_json, write_jsonl


def human_spaces(humans_path: Path, cfg) -> dict[str, HumanSpace]:
    D = cfg.diversity
    out = {}
    for r in read_jsonl(humans_path):
        appr = [frozenset(describe(s["code"])["approach"]) for s in r["solutions"]]
        out[r["task_id"]] = HumanSpace(appr, D.tau, D.rare)
    return out


def _entropy_profile(rows, n_bins=10, max_abs=256):
    """Mean entropy by absolute token position, by decile of relative position, and the share
    of a sequence's total entropy that falls in its first 10% of tokens."""
    abs_sum, abs_n = np.zeros(max_abs), np.zeros(max_abs)
    rel_sum, rel_n = np.zeros(n_bins), np.zeros(n_bins)
    early_share = []
    for ent in rows:
        e = np.asarray(ent, float)
        if len(e) < 10:
            continue
        k = min(len(e), max_abs)
        abs_sum[:k] += e[:k]
        abs_n[:k] += 1
        b = np.minimum((np.arange(len(e)) * n_bins) // len(e), n_bins - 1)
        np.add.at(rel_sum, b, e)
        np.add.at(rel_n, b, 1)
        tot = e.sum()
        if tot > 0:
            early_share.append(e[: max(1, len(e) // 10)].sum() / tot)
    with np.errstate(invalid="ignore"):
        return {"by_pos": (abs_sum / abs_n).round(4).tolist(), "by_pos_n": abs_n.astype(int).tolist(),
                "by_decile": (rel_sum / rel_n).round(4).tolist(),
                "early10_share": float(np.mean(early_share)) if early_share else float("nan"),
                "mean": float(rel_sum.sum() / rel_n.sum()) if rel_n.sum() else float("nan")}


def metrics(tasks: list[dict], run_dir: Path, cfg, hs: dict[str, HumanSpace] | None) -> dict:
    D, temps = cfg.diversity, cfg.score.temperatures
    judged = {r["task_id"]: r for r in read_jsonl(run_dir / "judged.jsonl.gz")}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(run_dir / "samples.jsonl.gz")}
    scores = {r["task_id"]: r for r in read_jsonl(run_dir / "scores.jsonl.gz")}
    by_id = {t["task_id"]: t for t in tasks}
    ids = [i for i in by_id if i in judged]
    sql = by_id[ids[0]].get("kind") == "sql"
    desc_fn = (lambda s: describe_sql(prompts.extract_sql(s) or "")) if sql else (lambda s: describe(prompts.extract_code(s) or ""))

    per_task = []
    for i in ids:
        j = judged[i]
        ok = j["passes"]
        if j.get("compliant") is not None:
            ok = [a and b for a, b in zip(ok, j["compliant"])]
        n, c = len(ok), sum(ok)
        progs = [desc_fn(t) for t, good in zip(samples[i], ok) if good]
        div = task_diversity(progs, hs.get(i) if hs else None, D.m, D.reps, D.kl_alpha, D.seed)
        row = {"task_id": i, "n": n, "c": c, "greedy_pass": j["greedy_pass"],
               "pass@1": cal.pass_at_k(n, c, 1), "pass@10": cal.pass_at_k(n, c, 10),
               "pass@100": cal.pass_at_k(n, c, 100) if n >= 100 else None, "div": div}
        if progs:
            appr = Counter(tuple(p["approach"]) for p in progs)
            row["top_approach"], cnt = appr.most_common(1)[0]
            row["top_approach_share"] = cnt / len(progs)
            feats = Counter(f for p in progs for f in set(p["approach"]))
            row["feature_share"] = {f: round(v / len(progs), 4) for f, v in feats.items()}
        s = scores.get(i)
        if s and s.get("greedy"):
            g = s["greedy"]
            row["conf_tok"] = [math.exp(lp / max(1, g["ntok"])) for lp in g["lp"]]
            row["conf_seq"] = [math.exp(lp) for lp in g["lp"]]
        per_task.append(row)
    write_jsonl(run_dir / "per_task.jsonl.gz", per_task)

    m = {"n_tasks": len(per_task),
         "greedy_pass@1": _mean([r["greedy_pass"] for r in per_task if r["greedy_pass"] is not None]),
         "sample_pass@1": _mean([r["pass@1"] for r in per_task]),
         "pass@10": _mean([r["pass@10"] for r in per_task]),
         "pass@100": _mean([r["pass@100"] for r in per_task if r["pass@100"] is not None]),
         "solved_any": _mean([r["c"] > 0 for r in per_task]),
         "n_div_tasks": sum(r["div"] is not None for r in per_task)}
    # Diversity averaged over the tasks with >= m correct samples in this run. The report
    # step recomputes it on the tasks shared by all checkpoints of a model.
    keys = next((r["div"].keys() for r in per_task if r["div"]), [])
    for k in keys:
        m["div_" + k] = _mean([r["div"][k] for r in per_task if r["div"]])

    with_conf = [r for r in per_task if "conf_tok" in r and r["greedy_pass"] is not None]
    if with_conf:
        y = [r["greedy_pass"] for r in with_conf]
        j1 = temps.index(1.0)
        for name in ("tok", "seq"):
            conf = np.array([r[f"conf_{name}"] for r in with_conf])
            m[f"ece_{name}"] = cal.ece(conf[:, j1], y, cfg.calibration.n_bins)
            m[f"brier_{name}"] = cal.brier(conf[:, j1], y)
            m[f"mean_conf_{name}"] = float(conf[:, j1].mean())
            m[f"tempscale_{name}"] = cal.temperature_scaling(conf, temps, y, D.seed, cfg.calibration.n_bins)
        m["reliability_tok"] = cal.reliability(np.array([r["conf_tok"][j1] for r in with_conf]), y,
                                               cfg.calibration.n_bins)
    ent = [s["ent"] for r in scores.values() for s in r["seqs"] if s["kind"] == "sample"]
    if ent:
        m["entropy"] = _entropy_profile(ent)
    write_json(run_dir / "metrics.json", m)
    return m


def human_metrics(humans_path: Path, out_dir: Path, cfg, hs: dict[str, HumanSpace]) -> dict:
    """Humans measured exactly like a checkpoint: m random solutions per task vs the human space."""
    D = cfg.diversity
    per_task = []
    for r in read_jsonl(humans_path):
        progs = [describe(s["code"]) for s in r["solutions"]]
        div = task_diversity(progs, hs[r["task_id"]], D.m, D.reps, D.kl_alpha, D.seed)
        per_task.append({"task_id": r["task_id"], "n": len(progs), "c": len(progs), "div": div,
                         "feature_share": {f: round(v / len(progs), 4) for f, v in
                                           Counter(f for p in progs for f in set(p["approach"])).items()}})
    write_jsonl(out_dir / "per_task.jsonl.gz", per_task)
    m = {"n_tasks": len(per_task), "n_div_tasks": sum(r["div"] is not None for r in per_task)}
    for k in next((r["div"].keys() for r in per_task if r["div"]), []):
        m["div_" + k] = _mean([r["div"][k] for r in per_task if r["div"]])
    m["clusters_per_task"] = _mean([len(h.leaders) for h in hs.values()])
    write_json(out_dir / "metrics.json", m)
    return m


# --------------------------------------------------------------------------- bans


def ban_tasks(tasks: list[dict], tuned_run: Path, humans_path: Path, cfg) -> list[dict]:
    """For each task, the bannable feature the tuned model leans on most, provided enough
    humans solve the task without it (so another route exists)."""
    C = cfg.cost
    per = {r["task_id"]: r for r in read_jsonl(tuned_run / "per_task.jsonl.gz")}
    human_share = {}
    for r in read_jsonl(humans_path):
        appr = [set(describe(s["code"])["approach"]) for s in r["solutions"]]
        human_share[r["task_id"]] = {f: sum(violates(a, f) for a in appr) / len(appr) for f in BANS}
    out = []
    for t in tasks:
        r = per.get(t["task_id"])
        if not r or r["c"] < 4 or "feature_share" not in r:
            continue
        hsh = human_share.get(t["task_id"], {})
        cands = [(share, f) for f, share in r["feature_share"].items()
                 if f in BANS and share >= C.min_model_use and 1 - hsh.get(f, 1.0) >= C.min_human_avoid]
        if not cands:
            continue
        share, f = max(cands)
        out.append(t | {"ban": {"feature": f, "phrase": BANS[f], "tuned_share": share,
                                "human_avoid": 1 - hsh[f]}})
    return out


def shared_ban_tasks(tasks: list[dict], humans_path: Path, cfg) -> dict[str, list[dict]]:
    """Plan v2 shared bans: one fixed ban per task and tier, the same for every model.

    The ban is the bannable feature used by the most human solutions, among those used by
    >= min_human_use and avoided by >= min_human_avoid of them. Returns task rows per suite:
      sban        approach-tier ban (main result)
      sban-syn    syntax-tier ban (reported separately)
      ctl-self    self-evident control: a ban on a feature no human solution of the task uses
      ctl-neutral neutral extra sentence, no constraint
      ctl-prefix  prefix start: no instruction; the answer is begun with the first lines of a
                  human solution that avoids the approach-tier banned feature, and the model
                  finishes it. Separates "cannot take the other route" from "does not choose it".
    The self-evident and neutral controls cover every task that has a ban in either tier.
    """
    B = cfg.ban
    feats = [f for f in BANS if f != "b:all"]  # any/all are one ban
    share, total, humans = {}, Counter(), {}
    for r in read_jsonl(humans_path):
        appr = [set(describe(s["code"])["approach"]) for s in r["solutions"]]
        humans[r["task_id"]] = list(zip([s["code"] for s in r["solutions"]], appr))
        share[r["task_id"]] = {f: sum(violates(a, f) for a in appr) / len(appr) for f in feats}
        total.update({f: v for f, v in share[r["task_id"]].items()})
    common = [f for f, _ in sorted(total.items(), key=lambda x: (-x[1], x[0]))]
    out = {"sban": [], "sban-syn": [], "ctl-self": [], "ctl-neutral": [], "ctl-prefix": []}
    for t in tasks:
        sh = share.get(t["task_id"])
        if not sh:
            continue
        any_ban = False
        for tier, suite in (("approach", "sban"), ("syntax", "sban-syn")):
            cands = [(f, s) for f, s in sh.items() if ban_tier(f) == tier
                     and s >= B.min_human_use and 1 - s >= B.min_human_avoid]
            if not cands:
                continue
            f, s = min(cands, key=lambda x: (-x[1], x[0]))
            out[suite].append(t | {"ban": {"feature": f, "phrase": BANS[f], "tier": tier,
                                           "human_use": round(s, 4), "human_avoid": round(1 - s, 4)}})
            any_ban = True
            if tier == "approach":
                p = _prefix(humans[t["task_id"]], f, B.prefix_frac)
                if p:
                    out["ctl-prefix"].append(t | {"prefix": p, "ban": {"feature": f, "phrase": BANS[f], "tier": tier,
                                                                         "silent": True}})
        if not any_ban:
            continue
        # Self-evident: approach-tier features no human uses here; rotate over the five that
        # are most common elsewhere so the control is not one sentence repeated.
        unused = [f for f in common if sh[f] == 0 and ban_tier(f) == "approach"][:5]
        if unused:
            f = unused[random.Random(f"{B.seed}:{t['task_id']}").randrange(len(unused))]
            out["ctl-self"].append(t | {"ban": {"feature": f, "phrase": BANS[f], "tier": "control",
                                                "human_use": 0.0, "human_avoid": 1.0}})
        out["ctl-neutral"].append(t | {"note": B.neutral})
    return out


def wording_tasks(eval_tasks: list[dict], sban: list[dict], sban_syn: list[dict]) -> dict[str, list[dict]]:
    """The ban-following suites, built from the shared bans so that every ban stays the same.

      free         every problem that has a ban in either tier, with no ban in the prompt: a model's
                   own baseline for "correct and free of the banned feature"
      sban-end     the sban ban stated after the problem statement
      sban-strong  the sban ban stated as a hard requirement
      sban-sys     the sban ban stated in the system message
    """
    ids = {t["task_id"] for t in sban} | {t["task_id"] for t in sban_syn}
    out = {"free": [t for t in eval_tasks if t["task_id"] in ids]}
    for suite, place in (("sban-end", "end"), ("sban-strong", "strong"), ("sban-sys", "system")):
        out[suite] = [t | {"ban": t["ban"] | {"place": place}} for t in sban]
    return out


def _prefix(solutions: list[tuple[str, set]], feature: str, frac: float) -> str | None:
    """First lines of a human solution that avoids `feature`: one with the most common approach
    among the avoiders. At least 2 lines, never the whole program."""
    avoid = [(c, frozenset(a)) for c, a in solutions if not violates(a, feature)]
    if not avoid:
        return None
    top = Counter(a for _, a in avoid).most_common(1)[0][0]
    code = sorted(c for c, a in avoid if a == top)[0]
    lines = [l for l in code.replace("\r\n", "\n").split("\n") if l.strip()]
    k = min(max(2, math.ceil(frac * len(lines))), len(lines) - 1)
    if k < 1 or violates(set(describe("\n".join(lines))["approach"]), feature):
        return None
    return "\n".join(lines[:k])


def ban_summary(run_dir: Path) -> dict:
    """Three outcomes per sample: solved (passes and complies), violated the ban, complied but
    failed the tests. Runs without a ban (neutral control) count every sample as compliant."""
    rows = list(read_jsonl(run_dir / "judged.jsonl.gz"))
    if not rows:
        return {}
    per = []
    for r in rows:
        n = len(r["passes"])
        comp = r["compliant"] if r.get("compliant") is not None else [True] * n
        per.append({"task_id": r["task_id"], "n": n,
                    "success": sum(p and c for p, c in zip(r["passes"], comp)) / n,
                    "violated": sum(not c for c in comp) / n,
                    "complied_failed": sum(c and not p for p, c in zip(r["passes"], comp)) / n,
                    "pass_ignoring_ban": sum(r["passes"]) / n, "greedy_pass": r.get("greedy_pass")})
    write_jsonl(run_dir / "per_task.jsonl.gz", per)
    m = {"n_tasks": len(rows), "success": _mean([x["success"] for x in per]),
         "violated": _mean([x["violated"] for x in per]),
         "complied_failed": _mean([x["complied_failed"] for x in per]),
         "pass_ignoring_ban": _mean([x["pass_ignoring_ban"] for x in per]),
         "compliance": 1 - _mean([x["violated"] for x in per]),
         "solved_any": _mean([x["success"] > 0 for x in per])}
    write_json(run_dir / "metrics.json", m)
    return m


def paired_bootstrap(a: list[float], b: list[float], reps: int = 10000, seed: int = 0) -> dict:
    """Mean of b - a over tasks with a 95% bootstrap interval."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, (reps, len(d))).mean(1)
    return {"diff": float(d.mean()), "lo": float(np.quantile(boots, 0.025)),
            "hi": float(np.quantile(boots, 0.975)), "n": len(d)}


def hand_check(humans_path: Path, hs: dict[str, HumanSpace], out: Path, n_tasks: int = 20,
               per_cluster: int = 2, seed: int = 0) -> None:
    """Markdown sheet for checking the structural clusters by hand: for each sampled task,
    every human cluster with its leader features and two example solutions."""
    rng = random.Random(seed)
    rows = list(read_jsonl(humans_path))
    rows = rng.sample(rows, min(n_tasks, len(rows)))
    lines = ["# Structural clusters: hand check", "",
             "For each cluster mark whether its solutions share one approach (Y/N), and whether any",
             "two clusters on a task should be merged. Clusters are ordered by size.", ""]
    for r in rows:
        h = hs[r["task_id"]]
        groups: dict[int, list] = {}
        for s in r["solutions"]:
            groups.setdefault(h.assign(frozenset(describe(s["code"])["approach"])), []).append(s)
        lines += [f"## {r['task_id']} ({h.n} solutions, {len(h.leaders)} clusters)", ""]
        for k, leader in enumerate(h.leaders):
            ex = groups.get(k, [])
            lines += [f"### cluster {k}: {h.mass[k]:.0%} of solutions | same approach? [ ]", "",
                      "`" + " ".join(sorted(leader)) + "`", ""]
            for s in ex[:per_cluster]:
                lines += [f"```python\n# {s['sid']}\n{s['code'].strip()}\n```", ""]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines))
    print(f"wrote {out}")


def _mean(xs):
    xs = [float(x) for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return sum(xs) / len(xs) if xs else float("nan")
