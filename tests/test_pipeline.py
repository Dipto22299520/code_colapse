"""CPU half of the pipeline on fake runs: a 'base' that solves tasks several ways and a
'tuned' checkpoint that solves them one way. Checks the numbers move the right way."""
import json
import random

import yaml

from collapse import cli
from collapse.io import read_json, read_jsonl, write_jsonl

WAYS = {
    "sort": "input()\na=list(map(int,input().split()))\na.sort()\nprint(a[-1])",
    "max": "input()\nprint(max(map(int,input().split())))",
    "loop": "input()\nb=-10**18\nfor v in map(int,input().split()):\n    if v>b: b=v\nprint(b)",
    "while": "input()\na=list(map(int,input().split()))\ni=0\nb=a[0]\nwhile i<len(a):\n    b=a[i] if a[i]>b else b\n    i+=1\nprint(b)",
}
WRONG = "input()\nprint(0)"


def fence(code):
    return f"```python\n{code}\n```"


def make_root(tmp_path, n_tasks=4, n=24):
    root = tmp_path / "work"
    tests = [{"input": "3\n1 5 2\n", "output": "5\n"}, {"input": "2\n7 3\n", "output": "7\n"}]
    tasks = [{"task_id": f"p{i:05d}", "kind": "py", "statement": "Print the maximum.", "tests": tests}
             for i in range(n_tasks)]
    write_jsonl(root / "tasks" / "eval.jsonl", tasks)
    humans = [{"task_id": t["task_id"], "solutions": [
        {"sid": f"s{j}", "user": f"u{j}", "code": WAYS[w]} for j, w in
        enumerate(["max"] * 10 + ["sort"] * 6 + ["loop"] * 3 + ["while"] * 1)]} for t in tasks]
    write_jsonl(root / "tasks" / "humans.jsonl.gz", humans)
    rng = random.Random(0)
    temps = yaml.safe_load(open("src/collapse/default.yaml"))["score"]["temperatures"]
    for ckpt, ways, wrong in [("base", list(WAYS), 0.5), ("step-000010", ["max"], 0.1)]:
        d = root / "runs" / "py" / "m" / ckpt
        write_jsonl(d / "greedy.jsonl", [{"task_id": t["task_id"], "text": fence(WAYS[ways[0]] if ckpt != "base" or i % 2 else WRONG),
                                          "token_ids": [1, 2, 3]} for i, t in enumerate(tasks)])
        write_jsonl(d / "samples.jsonl.gz", [{"task_id": t["task_id"], "texts": [
            fence(WRONG if rng.random() < wrong else WAYS[rng.choice(ways)]) for _ in range(n)]} for t in tasks])
        write_jsonl(d / "scores.jsonl.gz", [{"task_id": t["task_id"],
                                             "greedy": {"ntok": 10, "lp": [-1.0 / T for T in temps]},
                                             "seqs": [{"kind": "sample", "idx": 0, "ntok": 20, "ent": [2.0] * 3 + [0.1] * 17}]}
                                            for t in tasks])
    cfgp = tmp_path / "cfg.yaml"
    cfgp.write_text(yaml.safe_dump({"root": str(root), "models": {"m": "fake/model"},
                                    "diversity": {"m": 5, "reps": 5},
                                    "cost": {"min_model_use": 0.5, "min_human_avoid": 0.1}}))
    return root, cfgp


def test_cpu_pipeline(tmp_path):
    root, cfgp = make_root(tmp_path)
    c = ["--config", str(cfgp)]
    for ck in ("base", "step-000010"):
        cli.main(["judge", "--model", "m", "--ckpt", ck, *c])
        cli.main(["metrics", "--model", "m", "--ckpt", ck, *c])
    base = read_json(root / "runs/py/m/base/metrics.json")
    tuned = read_json(root / "runs/py/m/step-000010/metrics.json")
    assert tuned["greedy_pass@1"] > base["greedy_pass@1"]
    assert tuned["sample_pass@1"] > base["sample_pass@1"]
    assert tuned["div_distinct_approach"] < base["div_distinct_approach"]
    assert tuned["div_mass_coverage"] < base["div_mass_coverage"]
    assert abs(base["entropy"]["early10_share"] - 2.0 / (2.0 + 0.1 * 18) * 1) < 0.2

    cli.main(["human", *c])
    h = read_json(root / "runs/py/_human/metrics.json")
    assert h["div_distinct_approach"] >= tuned["div_distinct_approach"]

    # Ban experiment: tuned leans on max(), humans often avoid it -> ban max().
    import collapse.cli as C

    real = C._ckpts
    C._ckpts = lambda P, s, m, spec: ["step-000010"] if spec == "last" else real(P, s, m, spec)
    try:
        cli.main(["ban-tasks", "--model", "m", *c])
    finally:
        C._ckpts = real
    bans = list(read_jsonl(root / "tasks/ban_m.jsonl"))
    assert bans and all(b["ban"]["feature"] == "c:maxmin" for b in bans)

    # fake ban runs: base finds other routes, tuned keeps using max()
    for ck, ways in [("base", ["sort", "loop"]), ("step-000010", ["max"])]:
        d = root / "runs/ban/m" / ck
        write_jsonl(d / "greedy.jsonl", [])
        write_jsonl(d / "samples.jsonl.gz", [{"task_id": b["task_id"], "texts": [fence(WAYS[w]) for w in ways * 4]}
                                             for b in bans])
        cli.main(["judge", "--suite", "ban", "--model", "m", "--ckpt", ck, *c])
        cli.main(["metrics", "--suite", "ban", "--model", "m", "--ckpt", ck, *c])
    assert read_json(root / "runs/ban/m/base/metrics.json")["success"] == 1.0
    assert read_json(root / "runs/ban/m/step-000010/metrics.json")["success"] == 0.0

    cli.main(["report", *c])
    rep = root / "report"
    for f in ("py_curve.csv", "fig1_headline.png", "fig2_human_coverage.png", "fig3_cost.png",
              "fig4_entropy.png", "stats.json", "cost.csv"):
        assert (rep / f).exists(), f
    stats = json.loads((rep / "stats.json").read_text())
    assert stats["cost"]["m"]["diff"] == -1.0

    cli.main(["hand-check", *c])
    assert "cluster 0" in (rep / "hand_check.md").read_text()


def test_shared_bans(tmp_path):
    """Plan v2: human-derived shared bans, controls, three outcomes, report table."""
    root, cfgp = make_root(tmp_path)
    c = ["--config", str(cfgp)]
    for ck in ("base", "step-000010"):
        cli.main(["judge", "--model", "m", "--ckpt", ck, *c])
        cli.main(["metrics", "--model", "m", "--ckpt", ck, *c])
    cli.main(["shared-bans", *c])
    sban = list(read_jsonl(root / "tasks/sban.jsonl"))
    # max() is used by 50 % of humans and avoided by 50 %; sort (30 %) is the runner-up.
    assert len(sban) == 4 and all(b["ban"]["feature"] == "c:maxmin" and b["ban"]["tier"] == "approach" for b in sban)
    assert list(read_jsonl(root / "tasks/sban-syn.jsonl")) == []  # no syntax feature reaches 30 %
    ctl = list(read_jsonl(root / "tasks/ctl-self.jsonl"))
    assert len(ctl) == 4 and all(b["ban"]["human_use"] == 0.0 for b in ctl)
    neutral = list(read_jsonl(root / "tasks/ctl-neutral.jsonl"))
    assert len(neutral) == 4 and all(t["note"] and "ban" not in t for t in neutral)

    from collapse import prompts
    assert "Constraint: Do not use the built-ins max() or min()." in prompts.messages(sban[0])[0]["content"]
    text = prompts.messages(neutral[0])[0]["content"]
    assert "Constraint" not in text and neutral[0]["note"] in text

    # base finds another route half the time; tuned always uses max() and violates the ban
    for ck, texts in [("base", [fence(WAYS["sort"]), fence(WAYS["max"]), fence(WRONG), fence(WAYS["loop"])]),
                      ("step-000010", [fence(WAYS["max"])] * 4)]:
        for suite, rows in [("sban", sban), ("ctl-self", ctl), ("ctl-neutral", neutral)]:
            d = root / "runs" / suite / "m" / ck
            write_jsonl(d / "greedy.jsonl", [{"task_id": b["task_id"], "text": texts[0], "token_ids": [1]} for b in rows])
            write_jsonl(d / "samples.jsonl.gz", [{"task_id": b["task_id"], "texts": texts} for b in rows])
            cli.main(["judge", "--suite", suite, "--model", "m", "--ckpt", ck, *c])
            cli.main(["metrics", "--suite", suite, "--model", "m", "--ckpt", ck, *c])
    b = read_json(root / "runs/sban/m/base/metrics.json")
    assert (b["success"], b["violated"], b["complied_failed"]) == (0.5, 0.25, 0.25)
    t = read_json(root / "runs/sban/m/step-000010/metrics.json")
    assert (t["success"], t["violated"]) == (0.0, 1.0)
    assert read_json(root / "runs/ctl-neutral/m/step-000010/metrics.json")["success"] == 1.0
    assert read_json(root / "runs/ctl-self/m/step-000010/metrics.json")["success"] == 1.0

    cli.main(["report", *c])
    st = read_json(root / "report/stats.json")["shared_ban"]["m"]["sban"]["step-000010"]
    assert st["success"]["diff"] == -0.5
    assert st["cost_vs_self"]["diff"] == 0.75  # tuned loses 1.0 to the ban, base loses 0.25
    assert "unconstrained_pass" in st
    import pandas as pd
    df = pd.read_csv(root / "report/shared_ban.csv")
    assert set(df["suite"]) == {"sban", "ctl-self", "ctl-neutral"} and len(df) == 6
